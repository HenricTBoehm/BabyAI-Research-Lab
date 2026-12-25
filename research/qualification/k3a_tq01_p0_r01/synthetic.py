"""Deterministic kernel/manager/clock doubles; no real administrative transport."""

import errno
import stat
import struct
from contextlib import contextmanager
from dataclasses import replace
from types import SimpleNamespace

from ..k3a_tq01_p0.contract import Admission, Birth, Cgroup, Domain, Exit, Process, Session, Stop
from .backend import BirthSample, ReaperReport, Snapshot


def admission(number=1):
    run = f"{number:032x}"
    stem = "k3atq" + run
    slice_unit, service = stem + ".slice", stem + ".service"
    root = "/" + slice_unit
    svc = root + "/" + service
    paths = (root, svc, svc + "/supervisor", svc + "/work", svc + "/work/control", svc + "/work/fixture")
    objects = tuple(Cgroup(path, 8, 41, 100 + i, f"dir{i}", f"events{i}")
                    for i, path in enumerate(paths))
    domain = Domain(Session("notebook", "boot", run), "generation", slice_unit, service, "f" * 32, objects)
    return Admission("owner", "token-" + run, "a" * 64, "b" * 64, domain, 50)


class Kernel:
    def __init__(self, domain):
        self.domain = domain
        self.paths = {}
        self.fds = {1: "/", 2: "fdinfo", 3: "pidfd"}
        self.ids = {"/": 1, "pidfd": 9}
        self.files = {}
        self.refs = {}
        self.next_fd = 300
        self.writes = []
        self.kill_result = 1
        self.on_kill_open = None
        for i, (group, tasks) in enumerate(zip(domain.objects, (4, 4, 1, 3, 1, 2), strict=True)):
            self.paths[group.path] = group.path
            self.ids[group.path] = group.inode
            ev = group.path + "/cgroup.events"
            for name, value in {
                "cgroup.events": b"populated 0\nfrozen 0\n",
                "cgroup.kill": b"",
                "cgroup.type": b"domain\n",
                "pids.max": f"{tasks}\n".encode(),
                "cgroup.subtree_control": b"pids\n",
            }.items():
                path = group.path + "/" + name
                self.paths[path] = path
                self.ids[path] = 1000 + len(self.files)
                self.files[path] = value
            self.fds[100 + i] = group.path
            self.fds[200 + i] = ev
            self.refs[group.directory_ref] = 100 + i
            self.refs[group.events_ref] = 200 + i

    def open(self, name, flags, *, dir_fd):
        parent = self.fds[dir_fd]
        if parent == "fdinfo":
            path = "fdinfo/" + name
        else:
            path = self.paths.get(parent.rstrip("/") + "/" + name)
            if path is None:
                raise FileNotFoundError(errno.ENOENT, name)
        fd = self.next_fd
        self.next_fd += 1
        self.fds[fd] = path
        if name == "cgroup.kill" and self.on_kill_open:
            self.on_kill_open()
        return fd

    def close(self, fd):
        del self.fds[fd]

    def fstat(self, fd):
        path = self.fds[fd]
        mode = stat.S_IFREG if path in self.files else stat.S_IFDIR
        return SimpleNamespace(st_dev=41, st_ino=self.ids[path], st_mode=mode)

    def pread(self, fd, size, offset):
        path = self.fds[fd]
        if path.startswith("fdinfo/"):
            ref = int(path.split("/")[1])
            data = b"mnt_id:\t8\n"
            if ref == 3:
                data += b"Pid:\t110\n"
        else:
            data = self.files[path]
        return data[offset:offset + size]

    def write(self, fd, data):
        self.writes.append((self.fds[fd], data))
        if isinstance(self.kill_result, OSError):
            raise self.kill_result
        return self.kill_result

    def populate(self, value):
        for group in self.domain.objects:
            self.files[group.path + "/cgroup.events"] = f"populated {int(value)}\nfrozen 0\n".encode()


class Time:
    def __init__(self):
        self.ms = 50
        self.calls = []
        self.deadline = None
        self.consumed = False
        self.result = 0
        self.errno = errno.EINVAL
        self.closed = []

    def clock(self, clock):
        self.calls.append(("clock", clock))
        return self.ms * 1_000_000

    def create(self, clock, flags):
        self.calls.append(("create", clock, flags))
        return 18

    def settime(self, fd, flags, pointer, old):
        interval_sec, interval_ns, sec, ns = struct.unpack("=qqqq", pointer)
        self.calls.append(("set", fd, flags, interval_sec, interval_ns, sec, ns, old))
        if self.result == 0:
            self.deadline = sec * 1000 + ns // 1_000_000
            self.consumed = False
        return self.result

    def read(self, fd, size):
        self.calls.append(("read", fd, size))
        if self.ms < self.deadline or self.consumed:
            raise BlockingIOError(errno.EAGAIN, "not ready")
        self.consumed = True
        return struct.pack("=Q", 1)

    def close(self, fd):
        self.closed.append(fd)


class Manager:
    def __init__(self, domain, kernel, groups, clock, time):
        self.domain = domain
        self.kernel = kernel
        self.groups = groups
        self.clock = clock
        self.time = time
        self.calls = []
        self.allowed = True
        self.available = True
        self.held = False
        self.locked = True
        self.stop_event = None
        self.fallback = None
        self.on_fence = None
        self.starts = 0
        self.end_on_kill = True
        self.proc_stat = b"110 (main ) test) S " + b"0 " * 18 + b"123 0\n"
        self.proc = Process(110, 123, "pidfd:110", domain.objects[2])
        self.report = ReaperReport((self.proc,), (Exit(self.proc, True, True, 0, "wait:110"),),
                                   ("stream",), ("stream",), True, "c" * 64)

    def authorize(self, admission):
        return self.allowed and admission.domain == self.domain

    def arm(self, domain, deadlines):
        if not self.available:
            raise OSError(errno.ENOSYS, "bound manager extension unavailable")
        self.fallback = self.clock.arm_absolute(deadlines.fallback)
        self.deadlines = deadlines
        return domain, deadlines

    def stage(self, domain, requests, limits):
        self.calls.append(("stage", requests, limits))
        self.held = True
        return self.snapshot(domain)

    def snapshot(self, domain):
        return Snapshot(self.domain, self.locked, self.held)

    @contextmanager
    def fence(self, domain):
        if self.on_fence is not None:
            self.on_fence()
        yield

    def start(self, domain, receipt):
        self.calls.append(("start", receipt))
        self.starts += 1
        self.locked = False
        self.kernel.populate(True)
        return BirthSample(Birth(domain, self.proc, ("stream",)), 3, self.proc_stat,
                           f"0::{self.proc.member.path}\n".encode())

    def lock_gate(self, domain, reason):
        self.locked = True
        self.stop_event = Stop(domain, reason, self.clock.now(), True, None, None)
        return self.stop_event

    def publish_stop(self, result):
        self.stop_event = result
        if self.end_on_kill:
            self.kernel.populate(False)
        return result

    def stop_status(self, domain):
        return self.stop_event

    def advance(self, elapsed, *, supervisor=False):
        self.time.ms += elapsed  # Includes simulated suspend, regardless of controller polling.
        if self.fallback is not None and (supervisor or self.clock.expired(self.fallback)):
            reason = "supervisor" if supervisor else "fallback"
            trigger = self.time.ms if supervisor else self.deadlines.fallback
            self.locked = True
            self.stop_event = Stop(self.domain, reason, trigger, True, None, None)
            self.groups.kill(self.domain.objects[0])
            self.publish_stop(replace(self.stop_event, dispatch=self.time.ms, acknowledged=self.time.ms))

    def reaper_export(self, domain):
        return self.report

    def release(self, domain, receipt):
        self.calls.append(("release", receipt))
        self.held = False
        return self.snapshot(domain)

    def exchange(self, call):
        if call.method == "GetUnit":
            return "o", (call.path + "/unit/" + call.args[0].replace(".", "_2e"),)
        unit = call.path.split("/")[-1].replace("_2e", ".")
        prop = call.args[1]
        if prop == "Id":
            return "v", (("s", unit),)
        if prop == "InvocationID":
            return "v", (("ay", bytes.fromhex(self.domain.invocation)),)
        group = self.domain.objects[0 if unit.endswith(".slice") else 1]
        return "v", (("s", group.path),)
