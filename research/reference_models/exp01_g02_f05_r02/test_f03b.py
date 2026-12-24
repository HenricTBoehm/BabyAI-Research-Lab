"""Synthetic commit/storage checks; no sandbox, W0 dispatch or learner start."""
from contextlib import closing
import errno
import inspect
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import controller as r04
import controller_f03b as c


H = c.Harness()
A, D, J, P = H.a, H.d, H.j, H.p
TOKEN, BINDING = "a"*64, "b"*64
HOST = D.Storage("/qualified", "/", "259:5", "/dev/synthetic", frozenset({"rw"}))
MOUNT = D.Mount("42", HOST._replace(target="/evidence", root="/private/run/session/data"),
                "ext4", frozenset({"rw"}))


class StorageTests(unittest.TestCase):
    def test_unbound_candidate_fails_before_host_preflight(self):
        with patch.object(c, "Harness") as harness:
            with self.assertRaisesRegex(c.Hold, "no qualified"):
                c.verify()
            harness.assert_not_called()
        self.assertIsNone(c.QUALIFIED_STORAGE)

    def test_live_tmpfs_and_unbound_storage_rejected(self):
        with D.opened(r04.EVIDENCE_PARENT) as fd:
            self.assertEqual(D.mount_at(fd).fstype, "tmpfs")
            with self.assertRaisesRegex(D.Hold, "filesystem"):
                D.qualified(fd, HOST)
            with self.assertRaisesRegex(D.Hold, "no qualified"):
                D.qualified(fd, None)

    def test_only_exact_writable_safe_mount_fixture(self):
        with patch.object(D, "mount_at", return_value=MOUNT):
            self.assertEqual(D.qualified(-1, HOST, outer=True), MOUNT)
            with self.assertRaisesRegex(D.Hold, "binding mismatch"):
                D.qualified(-1, HOST._replace(source="/dev/wrong"), outer=True)
            with self.assertRaisesRegex(D.Hold, "binding mismatch"):
                D.qualified(-1, HOST)
        candidates = [
            MOUNT._replace(fstype="nfs"),
            MOUNT._replace(options=frozenset({"ro"})),
            MOUNT._replace(storage=MOUNT.storage._replace(super_options=frozenset({"rw", "nobarrier"}))),
            MOUNT._replace(storage=MOUNT.storage._replace(target="/outside")),
        ]
        for mount in candidates:
            with self.subTest(mount=mount), patch.object(D, "mount_at", return_value=mount):
                with self.assertRaises(D.Hold):
                    D.qualified(-1, HOST, outer=True)

    def test_explicit_host_binding_and_phase_directory_chain(self):
        fixture = MOUNT._replace(storage=HOST)
        with patch.object(c, "QUALIFIED_STORAGE", HOST._asdict()):
            h = c.Harness()
            self.assertEqual(h.storage._asdict(), HOST._asdict())
            self.assertIs(type(h.storage), h.d.Storage)
        with tempfile.TemporaryDirectory() as work:
            path = Path(work)
            device = SimpleNamespace(st_mode=stat.S_IFBLK | 0o600, st_rdev=path.stat().st_dev)
            with (patch.object(D, "host_parent", D.opened),
                  patch.object(D, "mount_at", return_value=fixture),
                  patch.object(os, "stat", return_value=device)):
                root = D.new_root(path, HOST, P.OUTPUT)
                phase = root/"session"
                phase.mkdir(mode=0o700)
                (phase/"data").mkdir(mode=0o700)
                D.host_data(phase, HOST)
                alien = fixture._replace(id="43")
                with patch.object(D, "mount_at", side_effect=[fixture, alien]):
                    with self.assertRaisesRegex(D.Hold, "not on qualified mount"):
                        D.host_data(phase, HOST)

    def test_path_privacy_and_symlink(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work)
            with D.opened(path) as fd:
                D.private(fd)
                path.chmod(0o750)
                with self.assertRaisesRegex(D.Hold, "not private"):
                    D.private(fd)
            link = path/"link"
            link.symlink_to(path, target_is_directory=True)
            with self.assertRaises(OSError), D.opened(link):
                self.fail("followed a symlink")

    def test_capacity_checked_before_run_root_and_directory_sync_errors_propagate(self):
        with tempfile.TemporaryDirectory() as work:
            parent = Path(work)
            with (patch.object(D, "host_parent", D.opened),
                  patch.object(D, "qualified", return_value=MOUNT),
                  patch.object(D, "mount_at", return_value=MOUNT)):
                with self.assertRaisesRegex(D.Hold, "capacity"):
                    D.new_root(parent, HOST, 2**100)
                self.assertEqual(list(parent.iterdir()), [])
                with patch.object(os, "fsync", side_effect=[None, None, OSError(errno.EIO, "parent")]):
                    with self.assertRaises(OSError):
                        D.new_root(parent, HOST, P.OUTPUT)
                retained, = parent.iterdir()
                self.assertEqual(retained.stat().st_mode & 0o777, 0o700)


class CommitTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        fixture_mount = patch.object(D, "mount_at", return_value=MOUNT)
        fixture_mount.start()
        self.addCleanup(fixture_mount.stop)
        self.session = A.Session(H, P, self.root, TOKEN, BINDING, time.monotonic()+15,
                                 persist=self.persist)
        self.writer = J.SyntheticJournal.create(self.session.jroot, self.session.name)
        self.addCleanup(self.writer.close)
        self.receipt = self.session.jroot/J.RECEIPTS/"0001.json"
        self.calls, self.synced = [], []

    def persist(self, ordinal):
        D.sync_commit(self.root, HOST, MOUNT, J, ordinal)
        self.synced.append(ordinal)

    def exchange(self, req, expected):
        self.calls.append(req["kind"])
        if req["kind"] == "VERIFY-PREFIX":
            self.assertEqual(self.synced, [1])
            self.assertEqual(J.audit(self.session.jroot, self.session.name).head, expected["head"])

    def step(self):
        frame = H.fixture.ObservationFrame("plain", P.ACTIONS)
        with patch.object(H.fixture, "_transition_spec", return_value=(0, frame)) as kernel:
            self.session.step(self.writer, self.exchange)
            kernel.assert_called_once_with(0, "observe")

    def rows(self):
        with closing(J.connect(self.session.jroot, "ro")) as conn:
            return conn.execute("SELECT COUNT(*) FROM experience").fetchone()[0], J.check_pending(conn)

    def assert_held(self):
        self.assertEqual(self.session.mode, "HOLD")
        self.assertFalse(self.session.anchors)
        self.assertEqual(self.calls, ["PROPOSE"])
        with self.assertRaisesRegex(J.Hold, "held"):
            self.writer.prepare("observe", "plain")

    def test_commit_receipt_sync_and_read_only_replay(self):
        with closing(J.connect(self.session.jroot, "rw")) as conn:
            self.assertEqual(conn.execute("PRAGMA journal_mode").fetchone(), ("delete",))
            self.assertEqual(conn.execute("PRAGMA synchronous").fetchone(), (3,))
        self.step()
        self.assertEqual(self.calls, ["PROPOSE", "VERIFY-PREFIX"])
        self.assertEqual(self.rows(), (1, None))
        payload, head = list(P.records(TOKEN, A.SCRIPT[:1]))[0]
        self.assertEqual(self.receipt.read_bytes(), J.receipt_bytes(payload, head))
        self.writer.close()
        audit = J.audit(self.session.jroot, self.session.name, expected_head=head)
        self.assertEqual(audit.status, "VERIFIED-LOCAL-SYNTHETIC")
        self.assertEqual(len(audit.records), 1)
        with closing(J.connect(self.session.jroot, "ro")) as conn:
            row, = conn.execute("SELECT payload FROM experience ORDER BY ordinal").fetchall()
        stored = J.parse_canonical(row[0])
        replay = [(stored["intent"]["before"], stored["intent"]["action"], audit.records[0].after)]
        self.assertEqual(A.checkpoint(P, TOKEN, BINDING, replay),
                         (self.root/"checkpoint-01.json").read_bytes())
        self.assertEqual(self.rows(), (1, None))

    def test_postcommit_database_sync_error_closes_gate(self):
        fsync = os.fsync

        def fail(fd):
            if os.readlink(f"/proc/self/fd/{fd}").endswith("/"+J.DB):
                raise OSError(errno.EIO, "database sync")
            fsync(fd)

        with patch.object(os, "fsync", side_effect=fail), self.assertRaisesRegex(OSError, "database sync"):
            self.step()
        self.assert_held()
        self.assertEqual(self.rows(), (1, None))
        self.assertEqual(self.synced, [])
        self.assertTrue(self.receipt.exists())

    def test_receipt_sync_error_retains_pending_and_file(self):
        fsync = os.fsync

        def fail(fd):
            if os.readlink(f"/proc/self/fd/{fd}") == str(self.receipt):
                raise OSError(errno.EIO, "receipt sync")
            fsync(fd)

        with patch.object(os, "fsync", side_effect=fail), self.assertRaisesRegex(OSError, "receipt sync"):
            self.step()
        self.assert_held()
        self.assertIsNotNone(self.rows()[1])
        self.assertGreater(self.receipt.stat().st_size, 0)
        self.assertEqual(J.audit(self.session.jroot, self.session.name).status, "HOLD")

    def test_mount_change_after_confirmation_closes_gate(self):
        with patch.object(D, "mount_at", return_value=MOUNT._replace(id="43")):
            with self.assertRaisesRegex(D.Hold, "mount changed"):
                self.step()
        self.assert_held()
        self.assertEqual(self.rows(), (1, None))

    def test_lost_confirmation_after_final_commit(self):
        def lose(label):
            if label == "before-return":
                raise TimeoutError("lost confirmation")

        with patch.object(J, "_checkpoint", side_effect=lose), self.assertRaises(TimeoutError):
            self.step()
        self.assert_held()
        self.assertEqual(J.audit(self.session.jroot, self.session.name).status, "VERIFIED-LOCAL-SYNTHETIC")
        self.assertEqual(self.synced, [])

    def test_missing_and_tampered_receipt(self):
        confirm = self.writer.confirm

        def remove(*args):
            receipt = confirm(*args)
            self.receipt.rename(self.receipt.with_name("displaced"))
            return receipt

        with patch.object(self.writer, "confirm", side_effect=remove), self.assertRaises(FileNotFoundError):
            self.step()
        self.assert_held()
        self.receipt.with_name("displaced").rename(self.receipt)
        self.receipt.write_bytes(b"edited")
        self.assertEqual(J.audit(self.session.jroot, self.session.name).status, "HOLD")

    def test_tampering_after_confirmation_never_reaches_update(self):
        confirm = self.writer.confirm

        def corrupt(*args):
            receipt = confirm(*args)
            self.receipt.write_bytes(b"edited")
            return receipt

        with patch.object(self.writer, "confirm", side_effect=corrupt), self.assertRaisesRegex(P.Hold, "journal audit"):
            self.step()
        self.assert_held()

    def test_partial_receipt_write_storage_exhaustion(self):
        self.write_fault(errno.ENOSPC)

    def test_partial_receipt_write_io_error(self):
        self.write_fault(errno.EIO)

    def write_fault(self, code):
        write = os.write

        def partial(fd, raw):
            if os.readlink(f"/proc/self/fd/{fd}") == str(self.receipt):
                if os.fstat(fd).st_size:
                    raise OSError(code, os.strerror(code))
                return write(fd, raw[:7])
            return write(fd, raw)

        with patch.object(os, "write", side_effect=partial), self.assertRaises(OSError) as exc:
            self.step()
        self.assertEqual(exc.exception.errno, code)
        self.assert_held()
        self.assertEqual(self.rows()[0], 1)
        self.assertIsNotNone(self.rows()[1])
        self.assertEqual(self.receipt.stat().st_size, 7)

    def test_closed_valid_journal_alone_cannot_release_update(self):
        self.writer.confirm(self.writer.prepare("observe", "plain"), "plain")
        self.writer.close()
        detached = A.Session(H, P, self.root, TOKEN, BINDING, time.monotonic()+15)
        detached.prefix = list(A.SCRIPT[:1])
        self.assertEqual(detached.audit()["steps"], 1)
        for kind in ("VERIFY-PREFIX", "FINAL-REPLAY"):
            with self.subTest(kind=kind), self.assertRaisesRegex(P.Hold, "no acknowledged"):
                detached.exchange(self.exchange, kind)
        self.assertEqual(self.calls, [])

    def test_missing_persistence_gate_stops_before_proposal_or_write(self):
        self.session.persist = None
        with self.assertRaisesRegex(P.Hold, "no qualified persistence gate"):
            self.step()
        self.assertEqual(self.session.mode, "HOLD")
        self.assertEqual(self.calls, [])
        self.assertEqual(self.rows(), (0, None))
        self.assertEqual(list(self.root.iterdir()), [self.session.jroot])


class CrashTests(unittest.TestCase):
    def test_process_exit_after_db_commit_before_receipt(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)/"journal"
            code = """
import os, sys
from pathlib import Path
import controller_f03b
h = controller_f03b.Harness()
def crash(label):
    if label == 'experience-after-commit':
        os._exit(73)
h.j._checkpoint = crash
with h.j.SyntheticJournal.create(Path(sys.argv[1]), sys.argv[2]) as writer:
    writer.confirm(writer.prepare('observe', 'plain'), 'plain')
"""
            name = P.session(TOKEN)
            proc = subprocess.run([sys.executable, "-B", "-c", code, str(root), name],
                                  cwd=c.BASE, capture_output=True, timeout=5)
            self.assertEqual(proc.returncode, 73, proc.stderr)
            self.assertEqual(list((root/J.RECEIPTS).iterdir()), [])
            with closing(J.connect(root, "ro")) as conn:
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM experience").fetchone(), (1,))
                self.assertIsNotNone(J.check_pending(conn))
            self.assertEqual(J.audit(root, name).status, "HOLD")
            with self.assertRaises(FileExistsError):
                J.SyntheticJournal.create(root, name)


class IsolationTests(unittest.TestCase):
    def test_direct_and_fake_child_refusal(self):
        entry = str(c.BASE/"controller_f03b.py")
        for args in ([], ["--isolated-child", "session", "0", "canary", *["x"]*7],
                     ["--verify-development-only", "--override"]):
            with self.subTest(args=args):
                result = subprocess.run([sys.executable, "-I", "-S", "-B", entry, *args],
                                        capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 2)
                self.assertIn(b"EXP-G03 NOT AUTHORIZED", result.stderr)

    def test_arguments_and_learner_sources_unchanged(self):
        old = r04.Harness()
        for mode in ("fault", "session"):
            before, _ = r04.outer_command(old, "/stage", "/data", "/canary", 7, mode, 99)
            after, _ = c.outer_command(H, "/stage", "/data", "/canary", 7, mode, 99)
            self.assertEqual(after, [arg.replace("/controller.py", "/controller_f03b.py")
                                     for arg in before])
        for name in ("inner", "outer_checks", "outer_filter", "limits", "observe", "kill"):
            self.assertEqual(inspect.getsource(getattr(c, name)), inspect.getsource(getattr(r04, name)))
        self.assertEqual(inspect.getsource(c.Harness.stage), inspect.getsource(r04.Harness.stage))
        for name in ("protocol.py", "worker.py"):
            self.assertEqual(H.src[c.BASE/name], old.src[c.BASE/name])
        self.assertEqual(after[after.index("--bind")+1:after.index("--bind")+3],
                         ["/data", "/evidence"])
        new_sources = H.sources.keys() - old.sources.keys()
        self.assertEqual({path.name for path in new_sources},
                         {"controller_f03b.py", "adapter_f03b.py", "durability.py"})
        self.assertEqual(len(H.sources), 25)


if __name__ == "__main__":
    unittest.main()
