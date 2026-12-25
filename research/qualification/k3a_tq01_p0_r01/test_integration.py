"""Offline qualification. Only storage uses real files, under a private test root."""

import errno
import fcntl
import os
import sys
import tempfile
import time
import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from ..k3a_tq01_p0.contract import Denied, Phase, Science
from ..k3a_tq01_p0.ledger import LedgerError
from . import backend
from .backend import Candidate, LinuxPlatform
from .linux import Boottime, Cgroups, wait_child
from .store import Interlock, Status
from .synthetic import Kernel, Manager, Time, admission
from .systemd import Readback, maintenance


OPERATIONS = {
    "os.kill", "os.killpg", "os.fork", "os.forkpty", "os.exec", "os.system", "os.posix_spawn",
    "subprocess.Popen", "socket.__new__", "socket.connect", "ctypes.dlopen", "ctypes.dlsym",
}
attempts = []


def audit(event, args):
    if event in OPERATIONS:
        attempts.append(event)
        raise AssertionError(f"operational adapter reached: {event}")


sys.addaudithook(audit)


class PrivateStorage:
    """POSIX fixture with boundary-specific faults. Only trusted test FDs enter here."""

    def __init__(self):
        self.fail_at = None
        self.syncs = 0
        self.open_calls = []

    def __getattr__(self, name):
        if name in {"mkdir", "read", "listdir", "fstat", "stat"}:
            return getattr(os, name)
        raise AttributeError(name)

    def open(self, name, flags, mode=0o777, *, dir_fd):
        self.open_calls.append((name, flags))
        if self.fail_at == "create" and flags & os.O_CREAT:
            raise OSError(errno.ENOSPC, "create")
        if (name.endswith(".json") and not flags & os.O_CREAT
                and (self.fail_at == "any-reopen" or (self.fail_at == "reopen" and self.syncs >= 2))):
            raise OSError(errno.EIO, "reopen")
        return os.open(name, flags, mode, dir_fd=dir_fd)

    def write(self, fd, data):
        if self.fail_at == "before-write":
            raise OSError(errno.EIO, "before write")
        if self.fail_at == "partial":
            return os.write(fd, data[:7])
        return os.write(fd, data)

    def fsync(self, fd):
        self.syncs += 1
        i = self.syncs
        if self.fail_at == ("before-sync", i):
            raise OSError(errno.EIO, "before sync")
        os.fsync(fd)
        if self.fail_at == ("after-sync", i):
            raise OSError(errno.EIO, "sync acknowledgement lost")

    def close(self, fd):
        os.close(fd)
        if self.fail_at == "close" and self.syncs == 1:
            self.fail_at = None
            raise OSError(errno.EIO, "close")


def lock(fd):
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)


class Integration(unittest.TestCase):
    def setUp(self):
        self.req = admission()
        self.domain = self.req.domain
        self.temp = self.enterContext(tempfile.TemporaryDirectory(prefix="k3a-r01-", dir="/tmp/opencode"))
        self.parent = os.open(self.temp, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, self.parent)
        self.storage = PrivateStorage()
        self.anchor = None
        self.store = self.initialize()
        self.time = Time()
        self.clock = Boottime(self.time.clock, self.time.create, self.time.settime, lambda: self.time.errno, self.time)
        self.kernel = Kernel(self.domain)
        self.groups = Cgroups(self.kernel, 1, 2, self.kernel.refs)
        self.manager = Manager(self.domain, self.kernel, self.groups, self.clock, self.time)
        self.platform = LinuxPlatform(manager=self.manager, clock=self.clock, groups=self.groups,
                                      units=Readback(self.manager.exchange))

    def owner(self, op, head, adm, proof):
        return proof == "synthetic owner" and head == self.anchor

    def initialize(self):
        self.anchor = None
        store = Interlock.initialize(self.storage, lock, self.parent, os.getuid(), self.owner, "synthetic owner")
        self.addCleanup(store.close)
        return store

    def inspect(self):
        self.store.close()
        store = Interlock.inspect(self.storage, lock, self.parent, os.getuid(), self.owner)
        self.addCleanup(store.close)
        return store

    def make(self):
        self.anchor = self.store.head
        self.run_ledger = self.store.grant(self.req, expected_head=self.anchor, proof="synthetic owner")
        return Candidate(ledger=self.run_ledger, platform=self.platform)

    def begin(self):
        candidate = self.make()
        candidate.begin(self.req)
        return candidate

    def test_R01_T01_exact_parameters_and_success(self):
        candidate = self.begin()
        _, requests, limits = self.manager.calls[0]
        self.assertEqual(limits, (4, 4, 1, 3, 1, 2))
        for request, name in zip(requests, (self.domain.slice_unit, self.domain.service_unit), strict=True):
            self.assertEqual((request.path, request.interface, request.method, request.signature, request.result),
                             ("/org/freedesktop/systemd1", "org.freedesktop.systemd1.Manager",
                              "StartTransientUnit", "ssa(sv)a(sa(sv))", "o"))
            self.assertEqual(request.args[:2], (name, "fail"))
            self.assertEqual(request.args[-1], ())
        props = dict(requests[1].args[2])
        for name, value in {
            "TasksMax": ("t", 4), "Delegate": ("as", ("pids",)), "KillMode": ("s", "control-group"),
            "FinalKillSignal": ("i", 9), "LimitASSoft": ("t", 134217728), "LimitCORE": ("t", 0),
        }.items():
            self.assertEqual(props[name], value)
        self.assertEqual(maintenance(self.domain, 24)[0].args, (24,))
        self.assertEqual(maintenance(self.domain, 24)[1].args, (self.domain.service_unit, "fail"))
        self.kernel.populate(False)
        self.assertTrue(candidate.finish())
        self.assertEqual(candidate.backend.state.science, Science.PASS)
        self.assertEqual(self.inspect().status, Status.CLOSED)

    def test_R01_T02_authorization_and_kernel_permission(self):
        candidate = self.make()
        self.manager.allowed = False
        with self.assertRaises(Denied):
            candidate.begin(self.req)
        self.assertEqual(self.manager.starts, 0)
        self.assertEqual(self.kernel.writes, [])

    def test_R01_T03_wrong_unit_and_cgroup(self):
        readback = Readback(self.manager.exchange)
        self.manager.domain = replace(self.domain, invocation="1" * 32)
        with self.assertRaisesRegex(Denied, "invocation"):
            readback.verify(self.domain)
        group = self.domain.objects[0]
        with self.assertRaisesRegex(Denied, "replaced"):
            self.groups.verify(replace(group, inode=803))

    def test_R01_T04_identity_race_during_kill_open(self):
        candidate = self.begin()
        root = self.domain.objects[0].path
        self.kernel.ids["replacement"] = 901
        self.kernel.on_kill_open = lambda: self.kernel.paths.__setitem__(root, "replacement")
        candidate.fail()
        self.assertEqual(candidate.backend.state.phase, Phase.HOLD_UNRESOLVED)
        self.assertEqual(self.kernel.writes, [])

    def test_R01_T05_exact_absolute_boundary_and_suspend(self):
        candidate = self.begin()
        self.assertIn(("create", time.CLOCK_BOOTTIME, os.O_CLOEXEC | os.O_NONBLOCK), self.time.calls)
        self.assertIn(("set", 18, 1, 0, 0, 6, 50_000_000, None), self.time.calls)
        self.manager.advance(5999)
        self.assertEqual(self.kernel.writes, [])
        self.manager.advance(1)
        self.assertEqual(self.kernel.writes, [(self.domain.objects[0].path + "/cgroup.kill", b"1")])
        stop = self.manager.stop_event
        self.assertEqual((stop.trigger, stop.dispatch, stop.acknowledged), (6050, 6050, 6050))
        candidate.poll()
        self.assertEqual(candidate.backend.state.science, Science.FAIL)

    def test_R01_T06_failed_stop(self):
        candidate = self.begin()
        self.kernel.kill_result = PermissionError(errno.EACCES, "cgroup.kill")
        candidate.fail()
        self.assertEqual(candidate.backend.state.phase, Phase.HOLD_UNRESOLVED)
        self.assertIsNone(self.manager.stop_event.acknowledged)
        self.assertTrue(self.manager.held)

    def test_R01_T07_ack_is_not_exit(self):
        candidate = self.begin()
        self.manager.end_on_kill = False
        candidate.fail()
        self.assertIsNotNone(self.manager.stop_event.acknowledged)
        self.assertFalse(candidate.finish())
        self.assertTrue(self.manager.held)

    def test_R01_T08_reaper_and_eof(self):
        candidate = self.begin()
        self.kernel.populate(False)
        self.manager.report = replace(self.manager.report, eof=(),
                                      exits=(replace(self.manager.report.exits[0], wait_status=0x137f),))
        self.assertFalse(candidate.finish())
        self.assertNotEqual(candidate.backend.state.science, Science.PASS)

    def test_R01_T09_missing_domain(self):
        candidate = self.begin()
        del self.kernel.paths[self.domain.objects[0].path]
        self.assertFalse(candidate.finish())
        self.assertTrue(self.manager.held)

    def test_R01_T10_retention_loss(self):
        candidate = self.begin()
        self.kernel.populate(False)
        self.manager.held = False
        self.assertFalse(candidate.finish())
        self.assertEqual(self.store.status, Status.INCOMPLETE)

    def test_R01_T11_supervisor_exit_with_descendant(self):
        candidate = self.begin()
        self.manager.end_on_kill = False
        self.manager.advance(200, supervisor=True)
        self.assertEqual(self.manager.stop_event.reason, "supervisor")
        self.assertEqual(len(self.kernel.writes), 1)
        self.assertFalse(candidate.finish())

    def test_R01_T12_interrupted_open_preserves_prefix(self):
        candidate = self.make()
        self.storage.fail_at = "partial"
        with self.assertRaises(LedgerError):
            candidate.begin(self.req)
        self.assertEqual(self.manager.starts, 0)
        self.assertEqual((Path(self.temp) / "interlock" / "0002.json").stat().st_size, 7)
        self.storage.fail_at = None
        self.assertEqual(self.inspect().status, Status.DAMAGED)

    def test_R01_T13_lost_sync_ack_not_resumed(self):
        candidate = self.make()
        self.storage.syncs = 0
        self.storage.fail_at = ("after-sync", 2)
        with self.assertRaises(LedgerError):
            candidate.begin(self.req)
        self.assertEqual(self.manager.starts, 0)
        self.storage.fail_at = None
        recovered = self.inspect()
        self.assertEqual(recovered.status, Status.INCOMPLETE)
        self.assertIsNone(recovered.live)

    def test_R01_T14_release_requires_bound_owner_and_fresh_token(self):
        with self.assertRaises(Denied):
            self.store.grant(self.req, expected_head=self.store.head, proof="other")
        candidate = self.begin()
        self.kernel.populate(False)
        self.assertTrue(candidate.finish())
        store = self.inspect()
        with self.assertRaises(Denied):
            store.grant(admission(2), expected_head=self.anchor, proof="synthetic owner")
        self.anchor = store.head
        with self.assertRaises(Denied):
            store.grant(self.req, expected_head=self.anchor, proof="synthetic owner")
        self.assertTrue(store.grant(admission(2), expected_head=self.anchor, proof="synthetic owner").writable)

    def test_R01_T15_unavailable_and_ambiguous_interface(self):
        candidate = self.make()
        self.manager.available = False
        with self.assertRaisesRegex(OSError, "extension unavailable"):
            candidate.begin(self.req)
        self.assertEqual(self.manager.starts, 0)
        for reply in (None, ("o", ("/not/a/unit",)), ("s", ("name",)), ("o", ())):
            with self.subTest(reply=reply), self.assertRaises(Denied):
                Readback(lambda call: reply).verify(self.domain)

    def test_R01_T16_direct_activation_denied(self):
        with self.assertRaisesRegex(Denied, backend.INACTIVE):
            Candidate(ledger=None, platform=None)
        with self.assertRaisesRegex(Denied, backend.INACTIVE):
            LinuxPlatform(manager=None, clock=None, groups=None, units=None)

    def test_R01_T17_synthetic_adapters_only(self):
        self.assertIs(self.groups.io, self.kernel)
        self.assertIsInstance(self.manager, Manager)
        self.assertIsInstance(self.platform.clock.io, Time)
        self.assertIsInstance(self.storage, PrivateStorage)
        self.assertEqual(attempts, [])

    def test_storage_write_and_reopen_boundaries(self):
        faults = ("create", "before-write", "partial", ("before-sync", 1), ("after-sync", 1),
                  "close", ("before-sync", 2), ("after-sync", 2), "reopen")
        for fault in faults:
            with self.subTest(fault=fault), tempfile.TemporaryDirectory(dir=self.temp) as child:
                parent = os.open(child, os.O_RDONLY | os.O_DIRECTORY)
                io = PrivateStorage()
                self.anchor = None
                store = Interlock.initialize(io, lock, parent, os.getuid(), self.owner, "synthetic owner")
                try:
                    self.anchor = store.head
                    io.syncs, io.fail_at = 0, fault
                    with self.assertRaises(LedgerError):
                        store.grant(self.req, expected_head=self.anchor, proof="synthetic owner")
                    self.assertIsNone(store.live)
                    store.close()
                    io.fail_at = None
                    prior = Interlock.inspect(io, lock, parent, os.getuid(), self.owner)
                    try:
                        self.assertIsNone(prior.live)
                        expected = (Status.CLOSED if fault == "create" else Status.DAMAGED
                                    if fault in ("before-write", "partial") else Status.INCOMPLETE)
                        self.assertEqual(prior.status, expected)
                    finally:
                        prior.close()
                finally:
                    store.close()
                    os.close(parent)

    def test_init_parent_sync_and_missing_recovery(self):
        with tempfile.TemporaryDirectory(dir=self.temp) as child:
            parent = os.open(child, os.O_RDONLY | os.O_DIRECTORY)
            try:
                io = PrivateStorage()
                self.assertEqual(Interlock.inspect(io, lock, parent, os.getuid(), self.owner).status, Status.MISSING)
                io.fail_at = ("before-sync", 3)
                with self.assertRaises(LedgerError):
                    Interlock.initialize(io, lock, parent, os.getuid(), self.owner, "synthetic owner")
                io.fail_at = None
                with self.assertRaises(LedgerError):
                    Interlock.initialize(io, lock, parent, os.getuid(), self.owner, "synthetic owner")
                reopened = Interlock.inspect(io, lock, parent, os.getuid(), self.owner)
                try:
                    self.assertIsNone(reopened.live)
                    with self.assertRaises(Denied):
                        reopened.grant(self.req, expected_head=reopened.head, proof="synthetic owner")
                finally:
                    reopened.close()
            finally:
                os.close(parent)

    def test_conflicting_writer_and_failed_recovery_open(self):
        contested = Interlock.inspect(self.storage, lock, self.parent, os.getuid(), self.owner)
        self.assertEqual(contested.status, Status.DAMAGED)
        self.store.close()
        self.storage.fail_at = "any-reopen"
        self.assertEqual(self.inspect().status, Status.DAMAGED)

    def test_completion_ack_loss_requires_externally_anchored_head(self):
        candidate = self.begin()
        self.kernel.populate(False)
        original = self.storage.fsync

        def sync(fd):
            original(fd)
            if not self.manager.held and fd == self.store.fd:
                raise OSError(errno.EIO, "completion directory acknowledgement lost")

        with patch.object(self.storage, "fsync", sync), self.assertRaises(LedgerError):
            candidate.finish()
        self.assertEqual(self.store.status, Status.DAMAGED)
        recovered = self.inspect()
        self.assertEqual(recovered.status, Status.CLOSED)  # readable bytes, no live grant
        self.assertIsNone(recovered.live)
        with self.assertRaises(Denied):
            recovered.grant(admission(2), expected_head=recovered.head, proof="synthetic owner")

    def test_same_name_changed_history_before_grant(self):
        record = Path(self.temp) / "interlock" / "0000.json"
        record.write_bytes(record.read_bytes().replace(b"initialize", b"fabricated"))
        with self.assertRaises(LedgerError):
            self.make()
        self.assertEqual(self.store.status, Status.DAMAGED)

    def test_closure_release_refuses_replacement_during_sync(self):
        candidate = self.begin()
        self.kernel.populate(False)
        original = self.storage.fsync
        root = self.domain.objects[0].path

        def sync(fd):
            original(fd)
            if self.run_ledger.records[-1]["kind"] == "candidate":
                self.kernel.paths.pop(root, None)

        with patch.object(self.storage, "fsync", sync):
            self.assertFalse(candidate.finish())
        self.assertTrue(self.manager.held)
        self.assertIsNone(self.platform.released_receipt)

    def test_malformed_population_and_limits(self):
        group = self.domain.objects[0]
        for data in (b"frozen 0\n", b"populated 0", b"populated 0\npopulated 1\n", b"populated 2\n"):
            self.kernel.files[group.path + "/cgroup.events"] = data
            with self.subTest(data=data), self.assertRaises(Denied):
                self.groups.population(group)
        self.kernel.populate(False)
        self.kernel.files[group.path + "/pids.max"] = b"max\n"
        candidate = self.make()
        with self.assertRaisesRegex(Denied, "task limit"):
            candidate.begin(self.req)
        self.assertEqual(self.manager.starts, 0)

    def test_partial_kill_and_timer_syscall_failure(self):
        self.kernel.kill_result = 0
        with self.assertRaisesRegex(Denied, "incomplete"):
            self.groups.kill(self.domain.objects[0])
        self.time.result = -1
        with self.assertRaises(OSError) as caught:
            self.clock.arm_absolute(6050)
        self.assertEqual(caught.exception.errno, errno.EINVAL)
        self.assertEqual(self.time.closed, [18])

    def test_birth_mismatch_and_waitid_exit(self):
        candidate = self.make()
        self.manager.proc_stat = self.manager.proc_stat.replace(b"123", b"124")
        with self.assertRaisesRegex(Denied, "process identity"):
            candidate.begin(self.req)
        calls = []

        def wait(idtype, pidfd, flags):
            calls.append((idtype, pidfd, flags))
            return SimpleNamespace(si_signo=17, si_pid=110, si_code=2, si_status=9)

        self.assertEqual(wait_child(wait, 3, 110, consume=True), 9)
        self.assertEqual(calls, [(os.P_PIDFD, 3, os.WEXITED | os.WNOHANG)])
        self.assertIsNone(wait_child(lambda *_: None, 3, 110, consume=False))
        with self.assertRaises(Denied):
            wait_child(wait, 3, 111, consume=False)
        with self.assertRaises(ChildProcessError):
            wait_child(lambda *_: self.raise_no_child(), 3, 110, consume=True)

    @staticmethod
    def raise_no_child():
        raise ChildProcessError(errno.ECHILD, "not the reaper")

    def test_deadline_after_open_sync_prevents_start(self):
        candidate = self.make()
        original = self.storage.fsync

        def sync(fd):
            original(fd)
            if self.time.ms == 50:
                self.manager.advance(6000)

        with patch.object(self.storage, "fsync", sync), self.assertRaisesRegex(Denied, "staging outside"):
            candidate.begin(self.req)
        self.assertEqual(self.manager.starts, 0)

    def test_exclusive_cleanup_boundary_before_completion(self):
        candidate = self.begin()
        self.manager.advance(6000)
        # A late physical proof may be kept but must never certify science.
        self.manager.advance(8000)
        self.assertTrue(candidate.finish())
        self.assertEqual(candidate.backend.state.science, Science.FAIL)
        self.assertTrue(candidate.backend.state.late)


if __name__ == "__main__":
    before = len(os.listdir("/proc/self/task"))
    result = unittest.main(verbosity=2, exit=False).result
    after = len(os.listdir("/proc/self/task"))
    print(f"synthetic_kernel_manager_clock=yes tasks_before={before} tasks_after={after} "
          f"real_operation_attempts={len(attempts)}")
    raise SystemExit(not result.wasSuccessful() or bool(attempts) or before != 1 or after != 1)
