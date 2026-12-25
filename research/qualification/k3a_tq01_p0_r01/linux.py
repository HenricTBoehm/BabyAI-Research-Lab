"""Linux ABI operations. No OS, libc, root descriptors or authority are bound by default."""

import errno
import os
import re
import signal
import stat
import struct
import time
from contextlib import contextmanager

from ..k3a_tq01_p0.contract import Denied, Population


DIR = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
READ = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW | os.O_CLOEXEC


def field(data, key):
    values = [line.partition(b":")[2].strip() for line in data.splitlines()
              if line.partition(b":")[0] == key]
    if len(values) != 1 or not values[0]:
        raise Denied("missing or ambiguous proc field")
    return values[0]


class Cgroups:
    """Uses supplied cgroup2 root and /proc/self/fdinfo directory FDs.

    The privileged owner must authenticate these roots in its own namespaces,
    keep all held descriptors alive, and inhibit prune/migration while bound.
    """

    def __init__(self, io, root, fdinfo, held):
        self.io = io
        self.root = root
        self.fdinfo = fdinfo
        self.held = dict(held)
        self.mount, self.device, _ = self.identity(root, directory=True)

    @contextmanager
    def opened(self, parent, name, flags):
        fd = self.io.open(name, flags, dir_fd=parent)
        try:
            yield fd
        finally:
            self.io.close(fd)

    def read(self, fd, limit=4096):
        data = self.io.pread(fd, limit + 1, 0)
        if not isinstance(data, bytes) or not data or len(data) > limit or not data.endswith(b"\n"):
            raise Denied("empty, oversized or incomplete kernel reply")
        # A short read is possible even below the requested bound.
        if self.io.pread(fd, 1, len(data)) != b"":
            raise Denied("truncated kernel reply")
        return data

    def info(self, fd):
        if type(fd) is not int or fd < 0:
            raise Denied("invalid descriptor")
        with self.opened(self.fdinfo, str(fd), READ) as info:
            return self.read(info)

    def identity(self, fd, *, directory=False):
        data = self.io.fstat(fd)
        mode = stat.S_ISDIR if directory else stat.S_ISREG
        mount = field(self.info(fd), b"mnt_id")
        if not mode(data.st_mode) or not mount.isdigit() or int(mount) <= 0 or data.st_ino <= 0:
            raise Denied("invalid held object identity")
        return int(mount), data.st_dev, data.st_ino

    def _descriptor(self, ref):
        if ref not in self.held:
            raise Denied("missing held reference")
        return self.held[ref]

    @contextmanager
    def _walk(self, parent, components):
        with self.opened(parent, components[0], DIR) as fd:
            if self.identity(fd, directory=True)[:2] != (self.mount, self.device):
                raise Denied("cgroup mount boundary changed")
            if len(components) == 1:
                yield fd
            else:
                with self._walk(fd, components[1:]) as child:
                    yield child

    def verify(self, group):
        if not re.fullmatch(r"(?:/[a-zA-Z0-9_.-]+){1,8}", group.path):
            raise Denied("invalid cgroup path")
        parts = group.path[1:].split("/")
        if any(part in (".", "..") for part in parts):
            raise Denied("cgroup path traversal")
        directory = self._descriptor(group.directory_ref)
        events = self._descriptor(group.events_ref)
        expected = group.mount, group.device, group.inode
        with self._walk(self.root, parts) as current:
            if not self.identity(directory, directory=True) == self.identity(current, directory=True) == expected:
                raise Denied("cgroup replaced")
            with self.opened(current, "cgroup.events", READ) as fresh:
                if self.identity(fresh) != self.identity(events) or self.identity(events)[:2] != expected[:2]:
                    raise Denied("cgroup.events reference replaced")
        return directory, events

    def population(self, group):
        _, events = self.verify(group)
        rows = [line.split() for line in self.read(events).splitlines()]
        if (any(len(row) != 2 or not row[1].isdigit() for row in rows)
                or len({row[0] for row in rows}) != len(rows)):
            raise Denied("invalid cgroup.events")
        value = dict(rows).get(b"populated")
        if value not in (b"0", b"1"):
            raise Denied("unavailable population bit")
        self.verify(group)
        return Population(group, value == b"1", group)

    def verify_limits(self, group, tasks, *, branching):
        directory, _ = self.verify(group)
        expected = {"cgroup.type": b"domain\n", "pids.max": f"{tasks}\n".encode()}
        for name, value in expected.items():
            with self.opened(directory, name, READ) as fd:
                if self.identity(fd)[:2] != (group.mount, group.device) or self.read(fd) != value:
                    raise Denied("invalid task limit or cgroup type")
        if branching:
            with self.opened(directory, "cgroup.subtree_control", READ) as fd:
                if (self.identity(fd)[:2] != (group.mount, group.device)
                        or b"pids" not in self.read(fd).split()):
                    raise Denied("pids controller not passed to children")
        self.verify(group)

    def kill(self, group):
        """Only for the already fenced original slice. Write acknowledgement only."""
        directory, _ = self.verify(group)
        flags = os.O_WRONLY | os.O_NONBLOCK | os.O_NOFOLLOW | os.O_CLOEXEC
        with self.opened(directory, "cgroup.kill", flags) as kill_fd:
            if self.identity(kill_fd)[:2] != (group.mount, group.device):
                raise Denied("kill descriptor mount mismatch")
            self.verify(group)
            count = self.io.write(kill_fd, b"1")
            if type(count) is not int or count != 1:
                raise Denied("incomplete cgroup.kill write")


class Boottime:
    """Linux x86-64 ABI. The injected timerfd_settime binding takes a
    pointer to the bytes buffer (e.g. ctypes c_char_p), not a string value.
    A libc binding must retain errno (e.g. use_errno=True).
    """

    def __init__(self, clock_gettime_ns, timerfd_create, timerfd_settime, get_errno, io):
        self.gettime = clock_gettime_ns
        self.create = timerfd_create
        self.settime = timerfd_settime
        self.errno = get_errno
        self.io = io

    def now(self):
        value = self.gettime(time.CLOCK_BOOTTIME)
        if type(value) is not int or value < 0:
            raise Denied("invalid CLOCK_BOOTTIME reading")
        return value // 1_000_000

    def arm_absolute(self, deadline_ms):
        if type(deadline_ms) is not int or not 0 < deadline_ms < 2**63 // 1_000_000:
            raise Denied("invalid absolute timer value")
        sec, ms = divmod(deadline_ms, 1000)
        spec = struct.pack("=qqqq", 0, 0, sec, ms * 1_000_000)
        fd = self.create(time.CLOCK_BOOTTIME, os.O_NONBLOCK | os.O_CLOEXEC)
        if fd == -1:
            raise OSError(self.errno() or errno.EIO, "timerfd_create")
        if type(fd) is not int or fd < 0:
            raise Denied("invalid timer descriptor")
        try:
            result = self.settime(fd, 1, spec, None)  # TFD_TIMER_ABSTIME
            if result == -1:
                raise OSError(self.errno() or errno.EIO, "timerfd_settime")
            if type(result) is not int or result != 0:
                raise Denied("invalid timerfd_settime reply")
        except (OSError, Denied):
            self.io.close(fd)
            raise
        return fd

    def expired(self, fd):
        try:
            data = self.io.read(fd, 8)
        except BlockingIOError as error:
            if error.errno == errno.EAGAIN:
                return False
            raise
        if len(data) != 8 or struct.unpack("=Q", data)[0] != 1:
            raise Denied("invalid one-shot timer expiry")
        return True


def verify_process(process, pidfd, stat_data, cgroup_data, groups):
    """Cross-check a live pidfd and /proc sample inside the manager's birth fence."""
    pid = field(groups.info(pidfd), b"Pid")
    prefix, end, rest = stat_data.rpartition(b") ")
    stat_pid, begin, _ = prefix.partition(b" (")
    fields = rest.split()  # starts at field 3; field 22 is starttime
    if (type(process.pid) is not int or process.pid <= 0
            or type(process.start) is not int or process.start < 0
            or pid != str(process.pid).encode() or stat_pid != pid or not begin or not end
            or len(fields) < 20 or fields[19] != str(process.start).encode()
            or cgroup_data != f"0::{process.member.path}\n".encode()):
        raise Denied("incomplete or different process identity")
    groups.verify(process.member)


def wait_child(waitid, pidfd, expected_pid, *, consume):
    """Call only in the owning reaper; no ECHILD-to-success translation."""
    if type(pidfd) is not int or pidfd < 0 or type(expected_pid) is not int or expected_pid <= 0:
        raise Denied("invalid wait identity")
    flags = os.WEXITED | os.WNOHANG
    if not consume:
        flags |= os.WNOWAIT
    result = waitid(os.P_PIDFD, pidfd, flags)
    if result is None:
        return None
    if (getattr(result, "si_signo", None) != signal.SIGCHLD
            or getattr(result, "si_pid", None) != expected_pid):
        raise Denied("waitid returned a different event")
    return validate_status(getattr(result, "si_code", None), getattr(result, "si_status", None))


def validate_status(code, status):
    # Linux CLD_EXITED=1, CLD_KILLED=2, CLD_DUMPED=3. Never count trap/stop/continue.
    if (type(code) is not int or type(status) is not int
            or not ((code == 1 and 0 <= status <= 255)
                    or (code in (2, 3) and 1 <= status <= 64))):
        raise Denied("not a terminal wait status")
    if code == 1:
        return status << 8
    return status | (0x80 if code == 3 else 0)
