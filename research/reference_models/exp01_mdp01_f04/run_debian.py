"""Exactly one fixed eight-step writer; post-exit audit in a serial read-only child."""

import os
from pathlib import Path
import re
import sys
import tempfile
from unittest.mock import patch

# Preserve F02's qualified -I -S -B startup. Normal imports are for tests only.
if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    __package__ = "research.reference_models.exp01_mdp01_f04"

from ..exp01_mdp01_f01 import communication as wire, controller as f01, environment
from ..exp01_mdp01_f01 import persistence as legacy, sources
from ..exp01_mdp01_f02 import linux, transport
from ..exp01_mdp01_f03 import adapter, qualify, storage
from . import budget
from .supervisor import Supervisor, timer

STEPS = storage.STEP_LIMIT
HERE = Path(__file__).resolve().parent
require = sources.require


def verify_manifest():
    raw = (HERE / "SHA256SUMS").read_bytes()
    seen = set()
    for digest, path in sources.entries(raw):
        require(not path.is_absolute() and ".." not in path.parts and path not in seen,
                "F04 invalid source manifest")
        require(sources.sha((sources.REPO / path).read_bytes()) == digest, f"source mismatch: {path}")
        seen.add(path)
    require({p.relative_to(sources.REPO) for p in HERE.glob("*.py")} <= seen, "missing F04 source pins")
    return sources.sha(raw)


class BoundSandbox:
    def __init__(self, sandbox, admission):
        self.sandbox = sandbox
        self.admission = admission
        self.active = False

    def run(self, request, *, mode, deadline, verify):
        admission = self.admission
        try:
            require(not self.active and mode == "exchange", "F04 serial exchange only")
            admission.launch(request)
            self.active = True
            remaining = transport.remaining
            create_filter = self.sandbox.r.create_filter

            def work_remaining(deadline):
                admission.lease.work()
                return remaining(deadline)

            def bounded_filter(fd):
                with storage.file_limit(budget.FILTER_BYTES):
                    return create_filter(fd)

            class ClockedPipes(transport.Pipes):
                def exchange(self, *args):
                    # Check BOOTTIME before reads/waits and again at F02's send gate.
                    # F02 cleanup retains its separate deadline and never sends requests.
                    with patch.object(transport, "remaining", work_remaining):
                        return super().exchange(*args)

            with (patch.object(transport, "Pipes", ClockedPipes),
                  patch.object(self.sandbox.r, "create_filter", bounded_filter)):
                reply = self.sandbox.run(request, mode=mode,
                                         deadline=min(deadline, admission.lease.monotonic_deadline()),
                                         verify=verify)
            admission.lease.work()
            return reply
        except BaseException:
            admission.held = True
            raise
        finally:
            self.active = False


class Session(adapter.Session):
    """Adds an absolute gate and a consumed step slot to the existing F03 controller."""

    def __init__(self, location, data, sandbox, admission):
        self.admission = admission
        super().__init__(location, data, sandbox, steps=admission.steps,
                         deadline=admission.lease.monotonic_deadline())

    def _work(self):
        self.admission._check()
        super()._work()

    def step(self, before):
        self._active()
        try:
            self.admission.step()
        except BaseException as exc:
            self._fail(exc)
            raise
        return super().step(before)

    def _fail(self, exc):
        self.admission.held = True
        return super()._fail(exc)


def run_root(location, nonce):
    require(re.fullmatch(r"[a-f0-9]{32}", nonce), "F04 invalid run identity")
    return location.parent / f"mdp01-f04-{nonce}"


def document(location, root, name, value):
    raw = legacy.document(value, storage.DOCUMENT)
    storage.case_document(location.journal, root, name, raw)
    return sources.sha(raw)


def writer_io():
    fields = {}
    for line in Path("/proc/self/io").read_text().splitlines():
        key, value = line.split(":")
        if key in ("wchar", "syscw", "write_bytes", "cancelled_write_bytes"):
            fields[key] = int(value)
    return fields


def writer(lease):
    lease.work()
    location = storage.Location()
    source = verify_manifest()
    root = run_root(location, lease.nonce)
    with location.checked() as (fd, _):
        stat = os.fstatvfs(fd)
        free = stat.f_bavail * stat.f_frsize
        require(free >= storage.REQUIRED_BYTES and stat.f_favail >= storage.REQUIRED_INODES,
                "F04 insufficient scratch capacity")
        reserve = budget.EvidenceReservation(STEPS, bytes_available=free, files_available=stat.f_favail)
        lease.work()
        os.mkdir(root.name, 0o700, dir_fd=fd)
        os.fsync(fd)
    with location.checked(root):
        binding = document(location, root, "f04-binding.json", {
            "nonce": lease.nonce, "source_sha256": source, "f03_source_sha256": location.source,
            "mode": "FIXED-SYNTHETIC-EIGHT", "seed": None, "t0_boottime_ms": lease.t0,
            "work_end_ms": lease.work_end, "total_end_ms": lease.total_end,
            "accepted_steps_limit": STEPS, "retained_bytes": reserve.retained_bytes,
            "retained_files": reserve.retained_files, "host_peak_logical_bytes": reserve.peak_bytes,
            "host_peak_files": reserve.peak_files, "observed_task_ceiling": budget.TASKS,
            "host_as_bytes": budget.HOST_AS, "retry": 0, "exploration": "NOT AUTHORIZED",
        })
    data, process = root / "data", root / "process"
    data.mkdir(mode=0o700)
    process.mkdir(mode=0o700)
    location.journal.fsync_dir(root)
    reports = qualify.ProcessReports(location.journal, process)
    admission = budget.Admission(lease, STEPS)
    with tempfile.TemporaryDirectory(prefix="stage-", dir=root) as work:
        sandbox = qualify.bounded_stage(Path(work), reports)
        lease.work()
        sandbox.verify_stage()
        run = Session(location, data, BoundSandbox(sandbox, admission), admission)
        try:
            for before, _ in environment.EIGHT:
                run.step(before)
            state = run.finish()
        finally:
            if run.status == "ACTIVE":
                run.interrupt()
        sandbox.verify_stage()
        require(sandbox.count == admission.starts == len(sandbox.record_hashes) == 2 * STEPS
                and not sandbox.hold, "F04 missing process receipts")
    lease.work()
    return {"binding_sha256": binding, "session": run.session, "terminal_sha256": run.terminal_sha,
            "model": state.fingerprint(), "process_sha256": sandbox.record_hashes,
            "stage_bytes": sandbox.stage_bytes, "stage_files": len(sandbox.staged),
            "stage_sha256": qualify.REQUIRE_STAGE, "writer_proc_io": writer_io()}


def check_process_report(journal, raw, expected_sha, seq, request, response):
    report = journal.parse_canonical(raw.decode("ascii").rstrip("\n"))
    require(sources.sha(raw) == expected_sha
            and report["session"] == wire.decode(request)["session"] and report["seq"] == seq
            and report["accepted"] and report["cleanup_complete"]
            and report["stdout_eof"] and report["stderr_eof"] and report["stdin_closed"]
            and report["exitcode"] == 0 and report["launcher_group_empty"]
            and report["stderr_bytes"] == 0
            and set(report["reaped_pids"]) == {int(pid) for pid in report["processes"]}
            and report["request_sha256"] == sources.sha(request)
            and report["response_sha256"] == sources.sha(response),
            "F02 report or pipe closure not bound to persistence")
    return report


def exact_f01(location, root, result, state):
    """Reconstruct the unchanged F01 reference in memory, without a second writer."""
    data = root / "data"
    _, files = sources.verify_sources()
    model = sources.load(sources.LEARNER, files)
    journal, identity = location.journal, result["session"]
    e = storage.Evidence(location, data / identity, STEPS)
    binding_raw = e.read("binding.json", legacy.BINDING_LIMIT)
    binding = previous = sources.sha(binding_raw)
    records = e.audit(identity, state.head, STEPS)
    manifest = journal.manifest(identity)
    reference = model.initial(journal.digest(manifest), journal.genesis(manifest))
    process = qualify.ProcessReports(journal, root / "process")
    totals = {"request_bytes": 0, "stdout_bytes": 0, "stderr_bytes": 0}
    largest = []
    identities = 0
    for n, (before, after) in enumerate(environment.EIGHT, 1):
        req, reply = f01.proposal_frames(model, reference, before)
        intent = journal.make_intent(manifest, n, reference.head, wire.decode(reply)["body"]["action"],
                                     before)
        _, head = journal.make_record(intent, after)
        require(records[n - 1] == journal.receipt_for(intent, after, head), "F01 receipt differs")
        raw = legacy.document(legacy.intent_doc(binding, previous, intent, req, reply), legacy.INTENT_LIMIT)
        require(e.read(legacy.intent_name(n), legacy.INTENT_LIMIT) == raw, "F01 intent differs")
        reference, update, answer = f01.update_frames(model, reference, intent, after, head)
        checkpoint = legacy.document(legacy.checkpoint_doc(binding, raw, head, update, answer),
                                     legacy.CHECKPOINT_LIMIT)
        require(e.read(legacy.checkpoint_name(n), legacy.CHECKPOINT_LIMIT) == checkpoint,
                "F01 checkpoint bytes differ")
        previous = sources.sha(checkpoint)
        for seq, request, response in ((2 * n - 2, req, reply), (2 * n - 1, update, answer)):
            report_raw = process.read(f"process-{seq + 1:02d}.json", linux.REPORT_LIMIT)
            report = check_process_report(journal, report_raw, result["process_sha256"][seq],
                                          seq, request, response)
            for key in totals:
                totals[key] += report[key]
            identities += len(report["processes"])
            largest.append(report["elapsed_ns"])
    require(reference == state and state.fingerprint() == result["model"],
            "F01 reference model differs")
    return {"exact_f01": True, "steps": state.steps, "checkpoint_sha256": previous,
            "model": state.fingerprint(), "learner_transport": totals,
            "f02_reaped_identities": identities, "max_exchange_ns": max(largest)}


def audit(lease, result):
    lease.work()
    location = storage.Location()
    root = run_root(location, lease.nonce)
    with location.checked(root):
        require({p.name for p in root.iterdir()} == {"f04-binding.json", "data", "process"},
                "incomplete stage cleanup or unexpected artifact")
        raw = storage.read(location.journal, root / "f04-binding.json")
        require(sources.sha(raw) == result["binding_sha256"], "F04 binding differs")
        state = adapter.reopen(location, root / "data", result["terminal_sha256"])
        facts = exact_f01(location, root, result, state)
        files = [p for p in root.rglob("*") if not p.is_dir()]
        size = sum(p.stat().st_size for p in files)
        cap, count = budget.retained_limits(STEPS)
        require(size <= cap - storage.DOCUMENT - budget.CLOSURE_BYTES and len(files) <= count - 2,
                "F04 retained evidence budget")
        facts.update(retained_before_audit_and_closure_bytes=size, retained_files_before_reports=len(files))
        # A fixed audit slot is reserved from the outset; primary session data stays read-only.
        facts["audit_sha256"] = document(location, root, "f04-audit.json", facts)
        lease.work()
        return facts


def publish(lease, result):
    location = storage.Location()
    root = run_root(location, lease.nonce)
    with location.checked(root) as (directory, _):
        binding = storage.read(location.journal, root / "f04-binding.json")
        record = location.journal.parse_canonical(binding.decode("ascii").rstrip("\n"))
        require(record["nonce"] == lease.nonce and record["t0_boottime_ms"] == lease.t0,
                "F04 missing or foreign binding")
        # A caller must also see exit 0 after this child's wait/EOF confirmation.
        raw = legacy.document(result | {"status": "OBSERVED_" + result["status"]},
                              budget.CLOSURE_BYTES)
        lease.work()
        fd = os.open("f04-closure.json", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o600, dir_fd=directory)
        with os.fdopen(fd, "wb") as stream:
            require(stream.write(raw) == len(raw), "F04 short closure write")
            stream.flush()
            os.fsync(stream.fileno())
        os.fsync(directory)
        location.journal.private_file(root / "f04-closure.json")
        fd = os.open("f04-closure.json", os.O_RDONLY | os.O_NOFOLLOW, dir_fd=directory)
        with os.fdopen(fd, "rb") as stream:
            require(stream.read(budget.CLOSURE_BYTES + 1) == raw, "F04 closure readback")
        return {"sha256": sources.sha(raw)}


def main(argv):
    if argv != ["--verify-development-only"]:
        print("EXP-G03 NOT AUTHORIZED", file=sys.stderr)
        return 2
    try:
        def limits():
            os.umask(0o077)
            budget.host_limits()

        result = Supervisor().run(writer, audit=audit, publish=publish, configure=limits)
        # Kept in the caller's private log, including wait/EOF of the publication child.
        raw = legacy.document(result, budget.CONSOLE_BYTES)
        require(sys.stdout.buffer.write(raw) == len(raw), "F04 short summary write")
        sys.stdout.buffer.flush()
        on_time = timer().now() < result["total_end_ms"]
        return 0 if result["status"] == "COMPLETE" and on_time else 2
    except (Exception, KeyboardInterrupt) as exc:
        print(f"F04 HOLD: {str(exc)[:320]}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
