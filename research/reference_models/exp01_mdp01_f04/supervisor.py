"""Single-threaded Linux subreaper; no controller I/O in the stop loop."""

import ctypes
import json
import os
from pathlib import Path
import select
import signal
import time

from ...qualification.k3a_tq01_p0_r01.linux import Boottime
from ..exp01_mdp01_f01 import communication as wire
from ..exp01_mdp01_f01.sources import Hold, require
from .budget import CLEANUP_MS, CONTROL_BYTES, TASKS, WORK_MS, Lease

LIBC = ctypes.CDLL(None, use_errno=True)
PR_SET_CHILD_SUBREAPER, PR_GET_CHILD_SUBREAPER = 36, 37
POLL_MS = 10
OBSERVATION_LIMIT = 512


def timer():
    return Boottime(time.clock_gettime_ns, LIBC.timerfd_create, LIBC.timerfd_settime,
                    ctypes.get_errno, os)


def prctl(option, arg):
    if LIBC.prctl(option, arg, 0, 0, 0):
        raise OSError(ctypes.get_errno(), "prctl")


def task_ids(pid):
    return list(Path(f"/proc/{pid}/task").iterdir())


def children(task):
    return [int(pid) for pid in (task / "children").read_text().split()]


def identity(pid):
    fields = Path(f"/proc/{pid}/stat").read_text().rsplit(") ", 1)[1].split()
    return int(fields[1]), int(fields[19])  # parent and starttime


class Observation:
    def __init__(self):
        self.live = {}
        self.ever = set()
        self.peak_tasks = self.peak_va_kib = self.peak_rss_kib = 0
        self.peak_roles = {}

    def capture(self):
        owner = os.getpid()
        todo = [(owner, task) for task in task_ids(owner)]
        counts = {}
        tasks = len(todo)
        va = rss = 0
        found = set()
        while todo:
            parent, task = todo.pop()
            try:
                child_ids = children(task)
            except FileNotFoundError:
                continue
            for pid in child_ids:
                try:
                    prior = identity(pid)
                    key = (pid, prior[1])
                    if prior[0] != parent or key in found:
                        continue
                    if key not in self.live:
                        fd = os.pidfd_open(pid)
                        try:
                            if identity(pid) != prior:
                                continue
                            self.live[key] = fd
                            fd = None
                        finally:
                            if fd is not None:
                                os.close(fd)
                    found.add(key)
                    self.ever.add(key)
                    require(len(self.ever) <= OBSERVATION_LIMIT, "F04 identity observation budget")
                    threads = task_ids(pid)
                    tasks += len(threads)
                    todo.extend((pid, thread) for thread in threads)
                    status = self.status(pid)
                    va += status.get("VmSize", 0)
                    rss += status.get("VmRSS", 0)
                    name = status.get("Name", "unknown")
                    counts[name] = counts.get(name, 0) + len(threads)
                except (FileNotFoundError, ProcessLookupError):
                    continue
        status = self.status(owner)
        self.peak_tasks = max(self.peak_tasks, tasks)
        self.peak_va_kib = max(self.peak_va_kib, va + status.get("VmSize", 0))
        self.peak_rss_kib = max(self.peak_rss_kib, rss + status.get("VmRSS", 0))
        for name, count in counts.items():
            self.peak_roles[name] = max(self.peak_roles.get(name, 0), count)
        return tasks

    @staticmethod
    def status(pid):
        result = {}
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            key, _, value = line.partition(":")
            if key in ("VmSize", "VmRSS"):
                result[key] = int(value.split()[0])
            elif key == "Name":
                result[key] = value.strip()[:16]
        return result

    def stop(self):
        errors = []
        for fd in self.live.values():
            try:
                signal.pidfd_send_signal(fd, signal.SIGKILL)
            except ProcessLookupError:
                continue
            except OSError as exc:
                errors.append(exc.errno)
        return errors

    def prune(self):
        for key, fd in tuple(self.live.items()):
            poll = select.poll()
            poll.register(fd, select.POLLHUP)
            if any(flags & select.POLLHUP for _, flags in poll.poll(0)):
                os.close(self.live.pop(key))

    def close(self):
        for fd in self.live.values():
            os.close(fd)

    def metrics(self):
        return {"peak_sampled_tasks_including_supervisor": self.peak_tasks,
                "peak_sampled_sum_va_kib": self.peak_va_kib,
                "peak_sampled_sum_rss_kib": self.peak_rss_kib,
                "peak_sampled_threads_by_child_comm": self.peak_roles,
                "sampled_identities": len(self.ever)}


def child_main(job, lease, read_fd, write_fd):
    os.close(read_fd)
    try:
        os.setsid()
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        signal.signal(signal.SIGTERM, signal.SIG_DFL)
        lease.work()
        value = job(lease)
        raw = wire.canonical(value) + b"\n"
        require(len(raw) <= CONTROL_BYTES, "F04 control message bound")
        require(os.write(write_fd, raw) == len(raw), "short control message")
        os._exit(0)
    except BaseException as exc:
        try:
            raw = wire.canonical({"error": type(exc).__name__, "detail": str(exc)[:320],
                                 "notes": [n[:160] for n in getattr(exc, "__notes__", [])[:2]]})
            os.write(write_fd, raw + b"\n")
        finally:
            os._exit(2)


class Supervisor:
    """Owns only its direct children and their otherwise-orphaned descendants."""

    def __init__(self, *, work_ms=WORK_MS, cleanup_ms=CLEANUP_MS, tasks=TASKS):
        require(0 < work_ms <= WORK_MS and 0 < cleanup_ms <= CLEANUP_MS and 1 < tasks <= TASKS,
                "F04 limits outside profile")
        self.work_ms, self.cleanup_ms, self.tasks = work_ms, cleanup_ms, tasks
        self.used = False
        self.cancelled = False

    def run(self, prepare, *, audit=None, publish=None, configure=None):
        require(not self.used, "F04 session consumed; no resume or retry")
        self.used = True
        clock = timer()
        lease = Lease(clock.now(), self.work_ms, self.cleanup_ms, os.urandom(16).hex())
        if configure is not None:
            configure()
        require(len(task_ids(os.getpid())) == 1, "F04 supervisor must be single-threaded")
        try:
            os.waitid(os.P_ALL, 0, os.WEXITED | os.WNOHANG | os.WNOWAIT)
        except ChildProcessError:
            pass
        else:
            raise Hold("F04 supervisor must start without children")
        prior = ctypes.c_int()
        prctl(PR_GET_CHILD_SUBREAPER, ctypes.byref(prior))
        prctl(PR_SET_CHILD_SUBREAPER, 1)
        observation = Observation()
        old = {}
        try:
            for sig in (signal.SIGINT, signal.SIGTERM):
                old[sig] = signal.signal(sig, self._cancel)
            first = self._phase(prepare, lease, clock, observation)
            phases = [first]
            if (first["accepted"] and audit is not None and not self.cancelled
                    and clock.now() < lease.work_end):
                phases.append(self._phase(lambda limit: audit(limit, first["message"]),
                                          lease, clock, observation))
            confirmed = clock.now()
            result = {"nonce": lease.nonce, "t0_ms": lease.t0, "work_end_ms": lease.work_end,
                      "total_end_ms": lease.total_end, "checked_ms": confirmed, "phases": phases,
                      "observed": observation.metrics(),
                      "status": ("COMPLETE" if all(p["accepted"] for p in phases)
                                 and confirmed < lease.work_end and not self.cancelled
                                 and (audit is None or len(phases) == 2) else "HOLD")}
            if publish is not None:
                # Do not let a blocked final write block the watchdog itself. This is
                # a serial child, started only with the earlier process domain empty.
                cutoff = min(lease.total_end, *(phase["cleanup_end_ms"] for phase in phases))
                closure = None
                if all(p["cleanup_confirmed"] for p in phases) and clock.now() < cutoff:
                    final = Lease(lease.t0, cutoff - lease.t0, 0, lease.nonce)
                    closure = self._phase(lambda limit: publish(limit, result), final, clock,
                                          observation, cleanup_role=True)
                result["publication"] = closure
                result["observed"] = observation.metrics()
                if (closure is None or not closure["accepted"] or clock.now() >= cutoff
                        or self.cancelled):
                    result["status"] = "HOLD"
            return result
        finally:
            for sig, handler in old.items():
                signal.signal(sig, handler)
            observation.close()
            prctl(PR_SET_CHILD_SUBREAPER, prior.value)

    def _cancel(self, *_):
        self.cancelled = True

    def _phase(self, job, lease, clock, observation, *, cleanup_role=False):
        lease.work()
        with PhaseIO(clock, lease.work_end) as io:
            root = os.fork()
            if root == 0:
                os.close(io.alarm)
                child_main(job, lease, io.reader, io.writer)
            os.close(io.writer)
            io.writer = None
            return self._watch(root, io, lease, clock, observation, cleanup_role)

    def _watch(self, root, io, lease, clock, observation, cleanup_role):
        reason = None
        requested = first_signal = root_wait = empty_at = None
        end = lease.total_end
        exits = {}
        errors = set()
        max_rss = 0
        user = system = 0.0
        # A direct child's PID cannot be reused until this reaper consumes its wait.
        key = None
        try:
            fd = os.pidfd_open(root)
            try:
                key = (root, identity(root)[1])
                observation.live[key] = fd
                observation.ever.add(key)
            except BaseException:
                os.close(fd)
                raise
        except Exception as exc:
            reason = f"root identity: {type(exc).__name__}"
            # Only the just-forked, not-yet-waited direct child can have this PID.
            if clock.now() < end:
                requested = clock.now()
                try:
                    os.kill(root, signal.SIGKILL)
                    first_signal = clock.now()
                except ProcessLookupError:
                    pass
                end = min(end, requested + self.cleanup_ms)
        while True:
            now = clock.now()
            if now >= lease.work_end:
                reason = reason or "work deadline"
            if self.cancelled and not cleanup_role:
                reason = reason or "external stop"
            if reason and requested is None:
                requested = now
                end = min(end, requested + self.cleanup_ms)
                if observation.live:
                    errors.update(observation.stop())
                    first_signal = clock.now()
                io.rearm(end, errors)
            try:
                if observation.capture() > self.tasks:
                    reason = reason or "observed task ceiling"
            except Exception as exc:
                reason = reason or f"observation: {type(exc).__name__}"
            empty = False
            while True:
                try:
                    pid, wait, usage = os.wait4(-1, os.WNOHANG)
                except ChildProcessError:
                    empty = True
                    break
                if not pid:
                    break
                max_rss = max(max_rss, usage.ru_maxrss)
                user += usage.ru_utime
                system += usage.ru_stime
                if pid == root and root_wait is None:
                    root_wait = (os.waitstatus_to_exitcode(wait), clock.now())
                if len(exits) < OBSERVATION_LIMIT:
                    exits[str(pid)] = os.waitstatus_to_exitcode(wait)
            observation.prune()
            if root_wait is not None:
                if root_wait[0] != 0:
                    reason = reason or "nonzero child exit"
                if not empty:
                    reason = reason or "remaining descendants"
            try:
                io.drain()
            except Exception as exc:
                reason = reason or f"control channel: {type(exc).__name__}"
            now = clock.now()
            if now >= lease.work_end:
                reason = reason or "work deadline"
            if reason:
                if requested is None:
                    requested = now
                    end = min(end, requested + self.cleanup_ms)
                if not empty:
                    errors.update(observation.stop())
                    if first_signal is None and observation.live:
                        first_signal = clock.now()
                io.rearm(end, errors)
            if empty and empty_at is None:
                empty_at = clock.now()
            if (empty and io.eof) or clock.now() >= end:
                break
            delay = min(POLL_MS, max(0, end - clock.now()))
            try:
                io.poll(delay)
            except Exception:
                reason = reason or "deadline timer failure"
                # The absolute BOOTTIME comparisons still drive stop/reaping.
                time.sleep(delay / 1000)
        checked = clock.now()
        clean = (root_wait is not None and key is not None and key not in observation.live
                 and not observation.live and empty_at is not None and io.eof and checked < end
                 and not errors)
        result = io.message()
        if not clean or result is None:
            reason = reason or "unconfirmed cleanup or missing closure message"
        return {"accepted": reason is None, "reason": reason, "stop_requested_ms": requested,
                "first_signal_batch_ms": first_signal, "root_pid": root, "root_wait": root_wait,
                "empty_ms": empty_at, "cleanup_end_ms": end, "checked_ms": checked,
                "cleanup_confirmed": clean, "control_eof": io.eof, "waited": exits,
                "signal_errors": sorted(errors), "message": result,
                "wait4_max_rss_kib": max_rss, "wait4_user_ms": int(user * 1000),
                "wait4_system_ms": int(system * 1000)}


class PhaseIO:
    def __init__(self, clock, deadline):
        self.clock, self.deadline = clock, deadline
        self.data = bytearray()
        self.eof = self.overflow = False

    def __enter__(self):
        self.alarm = self.clock.arm_absolute(self.deadline)
        try:
            self.reader, self.writer = os.pipe2(os.O_CLOEXEC | os.O_NONBLOCK)
        except BaseException:
            os.close(self.alarm)
            raise
        return self

    def drain(self):
        if not self.overflow and not self.eof:
            try:
                data = os.read(self.reader, CONTROL_BYTES + 1 - len(self.data))
            except BlockingIOError:
                return
            self.eof = not data
            self.data.extend(data)
            self.overflow = len(self.data) > CONTROL_BYTES
        require(not self.overflow, "control pipe overflow")

    def poll(self, delay):
        poll = select.poll()
        if not self.eof and not self.overflow:
            poll.register(self.reader, select.POLLIN)
        poll.register(self.alarm, select.POLLIN)
        if any(fd == self.alarm for fd, _ in poll.poll(delay)):
            self.clock.expired(self.alarm)

    def rearm(self, deadline, errors):
        if deadline != self.deadline and self.clock.now() < deadline:
            try:
                fd = self.clock.arm_absolute(deadline)
            except OSError as exc:
                errors.add(exc.errno or 0)
            else:
                os.close(self.alarm)
                self.alarm, self.deadline = fd, deadline

    def message(self):
        if not self.eof or self.overflow:
            return None
        try:
            value = json.loads(self.data)
            if type(value) is dict and wire.canonical(value) + b"\n" == self.data:
                return value
        except (ValueError, RecursionError):
            pass
        return None

    def __exit__(self, *_):
        for fd in (self.reader, self.writer, self.alarm):
            if fd is not None:
                os.close(fd)
