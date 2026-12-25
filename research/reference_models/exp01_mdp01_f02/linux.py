"""Flat, bounded development launcher using the pinned G01/G02 R01 sandbox."""

import os
from pathlib import Path
import select
import signal
import subprocess
import tempfile
import threading
import time

from ..exp01_mdp01_f01 import communication as wire
from ..exp01_mdp01_f01 import persistence as storage
from ..exp01_mdp01_f01 import sources
from . import contract, transport

HERE = Path(__file__).resolve().parent
ROOT = HERE.relative_to(sources.REPO)
MODELS = ROOT.parent
MANIFEST = HERE / "SHA256SUMS"
RUNTIME_SHA = "2e7c940dac771fad81c3959f8852a34b0ebabf239d5ca94a28aadaf66d7ff7d7"
STAGING_BYTES = 48 * 1024 * 1024
START_SECONDS = 3
MAX_TASKS = 4  # Bootstrap observation ceiling; fixed trusted launcher (see README).
REPORT_LIMIT = 8192
CANARY = b"MDP01-F02 fixed outside canary\n"
require = sources.require


def pinned():
    manifest = MANIFEST.read_bytes()
    files = {}
    for digest, path in sources.entries(manifest):
        require(not path.is_absolute() and ".." not in path.parts and path not in files,
                "invalid F02 manifest path")
        raw = (sources.REPO / path).read_bytes()
        require(sources.sha(raw) == digest, f"source mismatch: {path}")
        files[path] = raw
    _, f01 = sources.verify_sources()
    require(all(files.get(path) == raw for path, raw in f01.items()), "incomplete F01 source binding")
    return sources.sha(manifest), files


class Observation:
    """Capture identities before releasing the waiting process; prove reaping with pidfds."""

    def __init__(self, process, historical, record):
        self.proc, self.historical, self.record = process, historical, record
        self.fds = {}
        self.leaf = None

    def capture(self, *, ready=False):
        if self.proc.returncode is not None:
            require(not ready, "launcher already reaped")
            return
        for pid in sorted(self.historical.tree(self.proc.pid)):
            try:
                if pid not in self.fds:
                    self.fds[pid] = os.pidfd_open(pid)
                base = Path("/proc") / str(pid)
                cmd = (base / "cmdline").read_bytes().split(b"\0")
                status = dict(line.split(":", 1) for line in (base / "status").read_text().splitlines()
                              if ":" in line)
            except (FileNotFoundError, ProcessLookupError):
                continue
            threads = int(status["Threads"])
            name = Path(os.fsdecode(cmd[0])).name
            if cmd[:1] == [b"/runtime/bin/python3.12"] and b"/probe.py" in cmd:
                require(status["NSpid"].split()[-1] == "1", "learner is not namespace init")
                require(pid != self.proc.pid and self.leaf in (None, pid), "ambiguous learner PID")
                self.leaf = pid
            self.record["processes"][str(pid)] = {"name": name, "threads": threads}
            require(threads == 1, "unexpected launcher/learner thread count")
        require(len(self.fds) <= MAX_TASKS, "unexpected launcher/learner task count")
        if ready:
            require(self.leaf is not None and self.proc.pid in self.fds and len(self.fds) >= 2,
                    "separate learner not observed")
            self.record["learner_pid"] = self.leaf

    def stop(self):
        # Snapshot failures must not suppress kill of identities already pinned.
        try:
            self.capture()
        finally:
            for fd in self.fds.values():
                try:
                    signal.pidfd_send_signal(fd, signal.SIGKILL)
                except ProcessLookupError:
                    continue

    def verify(self, deadline):
        require(self.proc.pid in self.fds, "launcher identity missing")
        poll = select.poll()
        for pid, fd in self.fds.items():
            poll.register(fd, select.POLLHUP)
            events = poll.poll(max(1, int(transport.remaining(deadline) * 1000)))
            require(events and all(flags & select.POLLHUP for _, flags in events),
                    "missing pidfd reaping event")
            self.record["reaped_pids"].append(pid)
            poll.unregister(fd)
        try:
            os.killpg(self.proc.pid, 0)
        except ProcessLookupError:
            self.record["launcher_group_empty"] = True
        else:
            raise sources.Hold("launcher process group is not empty")

    def close(self):
        for fd in self.fds.values():
            os.close(fd)


class Sandbox:
    def __init__(self, working, evidence):
        self.evidence = evidence
        self.source_hash, self.files = pinned()
        load = lambda path: sources.load(MODELS / path, self.files)
        self.r = r = load("exp01_g01_f01_r01/isolate.py")
        self.g = g = load("exp01_g02_f01/isolate_learner.py")
        adapter = load("exp01_g02_f01_r01/isolate_learner_r01.py")
        self.historical = load("exp01_g02_f04/controller.py")
        self.inventory = load("exp01_g02_f02/controller.py").inventory
        r.requirements()
        require(threading.active_count() == 1 and len(os.listdir("/proc/self/task")) == 1,
                "launcher requires single-threaded controller")
        self.root = working / "root"
        self.root.mkdir()
        self.canary = working / "outside-canary"
        self.canary.write_bytes(CANARY)
        self.pairs = g.runtime_sources(r, r.pinned_prefix())
        require(sum(p.stat().st_size for p, _ in self.pairs) <= STAGING_BYTES, "runtime input bound")
        prior = g.pinned_sources()
        _, historical_files = sources.verify_sources()
        require(all(self.files[p.relative_to(sources.REPO)] == raw for p, raw in prior.items())
                and historical_files[sources.LEARNER] == prior[g.F03 / "learner.py"],
                "historical staged source binding")
        require(r.inventory_digest(r.source_inventory(self.pairs)) == RUNTIME_SHA,
                "runtime source inventory differs from qualified R01 target")
        self.hashes = g.stage(adapter.StageRuntime(r), self.root, self.pairs, prior,
                              self.files[ROOT / "worker.py"])
        g.write_source(self.root / "contract.py", self.files[ROOT / "contract.py"])
        g.write_source(self.root / "communication.py",
                       self.files[MODELS / "exp01_mdp01_f01/communication.py"])
        sizes = [path.stat().st_size for path in self.root.rglob("*") if path.is_file()]
        self.stage_bytes = sum(sizes)
        require(self.stage_bytes <= STAGING_BYTES and len(sizes) <= 256, "staging bound")
        self.staged = self.inventory(self.root)
        self.outer = [os.readlink("/proc/self/ns/" + name) for name in r.NAMESPACES]
        self.count = 0
        self.records = []
        self.record_hashes = []
        self.hold = False

    def verify_stage(self):
        require(self.inventory(self.root) == self.staged
                and self.r.source_inventory(self.pairs) == self.hashes
                and self.canary.read_bytes() == CANARY and pinned()[0] == self.source_hash,
                "staged runtime, sources or canary changed")

    def validate_ready(self, raw):
        require(raw.endswith(contract.PRIVATE), "missing private topology evidence")
        self.r.validate_report(0, raw[:-len(contract.PRIVATE)].decode("ascii"))

    def run(self, request, *, mode, deadline, verify):
        require(not self.hold and self.count < 20, "sandbox held or probe budget exhausted")
        require(mode in ("probe", "exchange", "timeout") and bool(request) == (mode == "exchange"),
                "fixed synthetic mode or request mismatch")
        self.count += 1
        record = {"kind": "LINUX-PROCESS-OBSERVATION", "mode": mode, "request_bytes": 0,
                  "stdout_bytes": 0, "stderr_bytes": 0, "stdout_eof": False, "stderr_eof": False,
                  "exitcode": None, "learner_pid": None, "processes": {}, "reaped_pids": [],
                  "launcher_group_empty": False, "cleanup_complete": False, "accepted": False}
        if request:
            req = wire.decode(request)["request"]
            record.update(session=req["session"], seq=req["seq"], head=req["head"],
                          bootstrap_sha256=sources.sha(request),
                          request_sha256=sources.sha(wire.encode(req)))
        self.records.append(record)
        started = time.monotonic_ns()
        start_deadline = min(started / 1e9 + START_SECONDS, deadline)
        try:
            transport.remaining(start_deadline)
            with tempfile.TemporaryFile(dir=self.root.parent) as filt:
                self.r.create_filter(filt.fileno())
                proc = subprocess.Popen(
                    [*self.r.command(self.root, filt.fileno(), self.outer, self.canary), mode],
                    env=self.r.CLEAN, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE, pass_fds=(filt.fileno(),), close_fds=True,
                    preexec_fn=self.r.limits, start_new_session=True, bufsize=0,
                )
            try:
                pipes = transport.Pipes(proc, record)
            except BaseException:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                finally:
                    proc.stdin.close()
                    proc.stdout.close()
                    proc.stderr.close()
                    record["exitcode"] = proc.wait(timeout=transport.CLEANUP_SECONDS)
                raise
            observer = Observation(proc, self.historical, record)
            failed = True
            try:
                pipes.open()
                observer.capture()
                result = pipes.exchange(request, self.validate_ready,
                                        lambda: observer.capture(ready=True), start_deadline, deadline)
                record["response_sha256"] = sources.sha(result)
                verify(result)
                failed = False
            finally:
                stop = time.monotonic()
                try:
                    pipes.stop(observer, stop + transport.CLEANUP_SECONDS, failed=failed)
                    record["cleanup_complete"] = True
                finally:
                    record["cleanup_ns"] = int((time.monotonic() - stop) * 1e9)
                    record["exitcode"] = proc.returncode
                    record["stdin_closed"] = proc.stdin.closed
                    observer.close()
                    pipes.close()
            transport.remaining(deadline)
            record["accepted"] = True
            return result
        except BaseException as exc:
            self.hold = True
            record["error"] = str(exc)[:320]
            raise
        finally:
            record["elapsed_ns"] = time.monotonic_ns() - started
            try:
                name = f"process-{self.count:02d}.json"
                raw = storage.document(record, REPORT_LIMIT)
                self.evidence.write(name, raw, REPORT_LIMIT)
                require(self.evidence.read(name, REPORT_LIMIT) == raw, "process evidence readback")
                self.record_hashes.append(sources.sha(raw))
            except BaseException:
                self.hold = True
                raise
