"""Bounded observation of one launch. This module never sends a request."""
import base64
from collections import Counter
import errno
import os
from pathlib import Path
import re
import select
import signal
import time

STREAM_CAP = 4096
PROCESS_CAP = 16
CAPTURE_SECONDS = 3
READY_SECONDS = 20
CLEANUP_SECONDS = 3
READY = b"G02-F02 READY\n"
NAMESPACES = ("user", "mnt", "pid", "net", "ipc", "uts", "cgroup")
PID_NAMESPACE = re.compile(r"pid:\[[1-9][0-9]*\]")


class ObservationError(RuntimeError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def exited(fd):
    poll = select.poll()
    poll.register(fd, select.POLLIN)
    for _, events in poll.poll(0):
        if events & (select.POLLNVAL | select.POLLERR):
            raise OSError(errno.EIO, "invalid pidfd poll result")
        return bool(events & (select.POLLIN | select.POLLHUP))
    return False


def status(path):
    return dict(line.split(":", 1) for line in path.read_text().splitlines() if ":" in line)


def start_ticks(path):
    # Field 22, after the last parenthesis delimiting the comm field.
    return int((path/"stat").read_text().rsplit(")", 1)[1].split()[19])


def missing_kind(exc):
    if exc.errno in (errno.ENOENT, errno.ESRCH):
        return "vanished"
    if exc.errno in (errno.EACCES, errno.EPERM):
        return "access-denied"
    raise exc


class Observer:
    """Retain bounded candidate metadata and require evidence of a distinct PID namespace."""
    def __init__(self):
        self.seen = {}
        self.fds = {}
        self.notes = Counter()
        self.leaf = None

    def tree(self, launcher):
        parents = {}
        scanned = 0
        for path in Path("/proc").iterdir():
            if not path.name.isdigit():
                continue
            if scanned >= 32768:
                raise ObservationError("procfs-snapshot-cap")
            scanned += 1
            try:
                st = status(path/"status")
            except OSError as exc:
                self.notes["procfs-status-"+missing_kind(exc)] += 1
                continue
            parents[int(path.name)] = int(st["PPid"])
        found = {launcher}
        while True:
            more = {pid for pid, parent in parents.items() if parent in found}-found
            if not more:
                return {pid: parents.get(pid) for pid in found}
            found.update(more)
            if len(found) > PROCESS_CAP:
                raise ObservationError("procfs-process-cap")

    def scan(self, launcher):
        confirmed_leaf = False
        for pid, parent in sorted(self.tree(launcher).items()):
            path = Path("/proc")/str(pid)
            if pid not in self.seen:
                if len(self.seen) >= PROCESS_CAP:
                    raise ObservationError("observation-history-cap")
                self.seen[pid] = {"pid": pid, "pidfd": False, "result": "not-inspected"}
            entry = self.seen[pid]
            try:
                if pid not in self.fds:
                    initial_ticks = start_ticks(path)
                    fd = os.pidfd_open(pid)
                    try:
                        if exited(fd) or start_ticks(path) != initial_ticks:
                            self.note_race(entry, "pidfd-identity-race")
                            continue
                        if parent is not None and int(status(path/"status")["PPid"]) != parent:
                            self.note_race(entry, "parent-changed")
                            continue
                        self.fds[pid] = fd
                    finally:
                        if pid not in self.fds:
                            os.close(fd)
                    entry["pidfd"] = True
                    entry["start_ticks"] = initial_ticks
                fd = self.fds[pid]
                if exited(fd):
                    self.note_race(entry, "pidfd-exited")
                    continue
                with (path/"cmdline").open("rb") as stream:
                    cmd = stream.read(STREAM_CAP+1)
                argv = cmd.split(b"\0")
                matches = (len(cmd) <= STREAM_CAP and argv[:1] == [b"/runtime/bin/python3.12"]
                           and b"/probe.py" in argv)
                st = status(path/"status")
                nspid = st.get("NSpid", "").split()
                if len(nspid) > 32 or any(not n.isascii() or not n.isdecimal() or len(n) > 10
                                          for n in nspid):
                    raise ObservationError("nspid-invalid")
                entry.update(parent=int(st["PPid"]), command_matches=matches,
                             nspid=[int(n) for n in nspid])
                ns = {}
                for name in NAMESPACES:
                    try:
                        ns[name] = os.readlink(path/"ns"/name)
                    except OSError as exc:
                        ns[name] = missing_kind(exc)
                entry["namespace_links"] = ns
            except OSError as exc:
                entry["result"] = missing_kind(exc)
                if entry["result"] == "vanished":
                    self.note_race(entry, "vanished")
                continue
            if exited(fd):
                self.note_race(entry, "pidfd-exited")
            elif parent is not None and entry["parent"] != parent:
                self.note_race(entry, "parent-changed")
            elif not matches:
                entry["result"] = "command-mismatch"
            elif not nspid:
                entry["result"] = "nspid-missing"
                raise ObservationError("nspid-missing")
            elif nspid[-1] != "1":
                entry["result"] = "not-namespace-init"
                raise ObservationError("not-namespace-init")
            elif (len(nspid) < 2 or entry["nspid"][0] != pid
                  or not PID_NAMESPACE.fullmatch(ns["pid"])
                  or ns["pid"] == os.readlink("/proc/self/ns/pid")):
                entry["result"] = "pid-namespace-unverified"
                raise ObservationError("pid-namespace-unverified")
            else:
                if self.leaf is not None and self.leaf != pid:
                    raise ObservationError("ambiguous-leaf")
                entry["result"] = "leaf-observed"
                self.leaf = pid
                confirmed_leaf = True
        if self.leaf is not None and (launcher not in self.fds or len(self.fds) < 2):
            raise ObservationError("incomplete-observed-tree")
        return confirmed_leaf and self.live_leaf()

    def note_race(self, entry, reason):
        entry["result"] = reason
        self.notes["candidate-"+reason] += 1

    def live_leaf(self):
        return self.leaf is not None and not exited(self.fds[self.leaf])

    def snapshot(self):
        return [{**entry, "pidfd_exited": exited(self.fds[pid]) if pid in self.fds else None}
                for pid, entry in sorted(self.seen.items())]

    def signal_remaining(self):
        signalled = []
        errors = []
        for pid, fd in self.fds.items():
            try:
                if not exited(fd):
                    signal.pidfd_send_signal(fd, signal.SIGKILL)
                    signalled.append(pid)
            except ProcessLookupError:
                pass
            except OSError as exc:
                errors.append({"operation": "pidfd-signal", "pid": pid, "errno": exc.errno})
        return signalled, errors

    def close(self):
        for fd in self.fds.values():
            os.close(fd)
        self.fds.clear()


class Pipes:
    def __init__(self):
        self.data = {"stdout": bytearray(), "stderr": bytearray()}
        self.truncated = {"stdout": False, "stderr": False}
        self.eof = {"stdout": False, "stderr": False}
        self.active = {}

    def attach(self, proc):
        for name in self.data:
            fd = getattr(proc, name).fileno()
            os.set_blocking(fd, False)
            self.active[fd] = name

    def drain(self, timeout=0):
        # Each stream reads at most its cap plus one byte over the entire run.
        for fd in select.select(list(self.active), [], [], timeout)[0]:
            name = self.active[fd]
            try:
                data = os.read(fd, STREAM_CAP+1-len(self.data[name]))
            except BlockingIOError:
                continue
            if not data:
                self.eof[name] = True
                del self.active[fd]
                continue
            remaining = STREAM_CAP-len(self.data[name])
            self.data[name].extend(data[:remaining])
            if len(data) > remaining:
                self.truncated[name] = True
                del self.active[fd]

    def report(self):
        return {name: {"base64": base64.b64encode(data).decode("ascii"),
                       "bytes": len(data), "truncated": self.truncated[name], "eof": self.eof[name]}
                for name, data in self.data.items()}


def termination(code):
    if code is None:
        return {"kind": "not-observed"}
    return {"kind": "exit" if code >= 0 else "signal", "value": abs(code)}


def launcher_status(proc):
    """Observe the exit without releasing the launcher PID before group cleanup."""
    info = os.waitid(os.P_PID, proc.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT)
    if info is None:
        return termination(None)
    return termination(info.si_status if info.si_code == os.CLD_EXITED else -info.si_status)


class Timeline:
    def __init__(self):
        self.start = time.monotonic_ns()
        self.events = []

    def add(self, event, **fields):
        self.events.append({"sequence": len(self.events) + 1,
                            "elapsed_ns": time.monotonic_ns() - self.start,
                            "event": event, **fields})


def read_start(proc, observer, pipes, deadline, validate, timeline):
    limit = min(deadline, time.monotonic()+CAPTURE_SECONDS)
    observed = False
    while True:
        pipes.drain()
        if any(pipes.truncated.values()):
            return "observation", "output-cap"
        if launcher_status(proc)["kind"] != "not-observed":
            reason = "launcher-ended-before-readiness" if observed else "launcher-ended-before-observation"
            return "termination", reason
        if time.monotonic() >= limit:
            return "timeout", "readiness-deadline" if observed else "observation-deadline"
        if not observer.scan(proc.pid):
            if observer.leaf is not None:
                if observer.live_leaf():
                    return "observation", "leaf-binding-lost"
                return "termination", "leaf-ended-before-readiness"
        else:
            if not observed:
                observed = True
                timeline.add("leaf-observed", pid=observer.leaf)
                limit = min(deadline, time.monotonic()+READY_SECONDS)
            raw = bytes(pipes.data["stdout"])
            if pipes.data["stderr"]:
                return "readiness", "unexpected-stderr"
            if raw.endswith(READY) and raw.splitlines()[-1] == READY.rstrip(b"\n"):
                try:
                    validate(raw[:-len(READY)])
                except Exception:
                    return "readiness", "invalid-kernel-report"
                if (time.monotonic() < limit and launcher_status(proc)["kind"] == "not-observed"
                        and observer.live_leaf()):
                    return "readiness", "observed-no-request"
                continue
        pipes.drain(min(.01, max(0, limit-time.monotonic())))


def cleanup(proc, observer, pipes):
    errors = []
    sent_group = False
    try:
        # A terminated session leader is still unreaped. Its group can contain
        # a descendant that was never visible in the procfs snapshot.
        os.killpg(proc.pid, signal.SIGKILL)
        sent_group = True
    except ProcessLookupError:
        pass
    except OSError as exc:
        errors.append({"operation": "kill-group", "errno": exc.errno})
    sent_pids, signal_errors = observer.signal_remaining()
    errors.extend(signal_errors)
    until = time.monotonic()+CLEANUP_SECONDS
    verify_pidfds = True
    tracked_exited = False
    while True:
        code = proc.poll()
        if verify_pidfds:
            try:
                tracked_exited = all(exited(fd) for fd in observer.fds.values())
            except OSError as exc:
                errors.append({"operation": "pidfd-poll", "errno": exc.errno})
                verify_pidfds = False
        remaining = until-time.monotonic()
        if remaining <= 0 or (code is not None and (tracked_exited or not verify_pidfds)
                              and not pipes.active):
            break
        try:
            pipes.drain(min(.01, remaining))
        except OSError as exc:
            if pipes.active:
                errors.append({"operation": "pipe-drain", "errno": exc.errno})
                pipes.active.clear()
    try:
        pipes.drain()
    except OSError as exc:
        errors.append({"operation": "final-drain", "errno": exc.errno})
    return {"group_signal_sent": sent_group, "pidfd_signals_sent": sent_pids,
             "launcher": termination(proc.poll()), "error": errors,
             "tracked_exit_verified": tracked_exited, "tracked_count": len(observer.fds),
             "deadline_reached": remaining <= 0}


def diagnose(launch, validate, deadline, publish, observer=None):
    observer = Observer() if observer is None else observer
    pipes = Pipes()
    timeline = Timeline()
    result = {"scope": "F05-R02-SINGLE-START-DIAGNOSTIC", "request_bytes_sent": 0,
              "events": timeline.events}
    proc = None
    try:
        try:
            if time.monotonic() >= deadline:
                result.update(phase="timeout", reason="deadline-before-launch")
            else:
                timeline.add("launch-attempt")
                proc = launch()
        except Exception as exc:
            result.update(phase="start", reason="launcher-start-failed",
                          exception=type(exc).__name__, errno=getattr(exc, "errno", None))
        if proc is not None:
            result["launcher_pid"] = proc.pid
            timeline.add("launcher-started", pid=proc.pid)
            try:
                pipes.attach(proc)
                result["phase"], result["reason"] = read_start(
                    proc, observer, pipes, deadline, validate, timeline)
            except ObservationError as exc:
                result.update(phase="observation", reason=exc.code)
            except Exception as exc:
                result.update(phase="observation", reason="diagnostic-io-error",
                              exception=type(exc).__name__, errno=getattr(exc, "errno", None))
    finally:
        try:
            races = {key: count for key, count in observer.notes.items()
                     if key.startswith("candidate-")}
            if races:
                timeline.add("observation-race-evidence", counts=races)
            if "phase" in result:
                timeline.add("diagnosis", phase=result["phase"], reason=result["reason"])
            if proc is not None:
                try:
                    try:
                        pipes.drain()
                        result["launcher_before_cleanup"] = launcher_status(proc)
                        result["processes_before_cleanup"] = observer.snapshot()
                    except Exception as exc:
                        result["capture_failure"] = {"exception": type(exc).__name__,
                                                     "errno": getattr(exc, "errno", None)}
                    finally:
                        result["streams_before_cleanup"] = pipes.report()
                        timeline.add("pre-cleanup-capture")
                        timeline.add("cleanup-started")
                        try:
                            result["cleanup"] = cleanup(proc, observer, pipes)
                            result["processes_after_cleanup"] = observer.snapshot()
                        except Exception as exc:
                            result["cleanup_failure"] = {"exception": type(exc).__name__,
                                                         "errno": getattr(exc, "errno", None)}
                            raise
                        finally:
                            timeline.add("cleanup-finished")
                finally:
                    for stream in (proc.stdin, proc.stdout, proc.stderr):
                        stream.close()
        finally:
            observer.close()
            result["streams"] = pipes.report()
            result["observation_notes"] = dict(observer.notes)
            timeline.add("report-ready")
            result["elapsed_ns"] = timeline.events[-1]["elapsed_ns"]
            publish(result)
    return result
