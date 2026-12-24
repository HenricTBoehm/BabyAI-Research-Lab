"""Only synthetic persistence and failure-injection tests; no learner or world."""
import hashlib
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from dataclasses import replace
from unittest.mock import patch, Mock
import journal as j

SESSION = "EXP-F02-SYNTHETIC-TEST"
OTHER = "EXP-F02-SYNTHETIC-OTHER"

def snapshot(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file() and not p.is_symlink()}

class JournalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)/"fresh"
        self.writer = j.SyntheticJournal.create(self.root,SESSION)
        self.addCleanup(self.writer.close)

    def verify(self, head=None):
        return j.audit(self.root,SESSION,expected_head=head)

    def commit(self, action="observe", before="plain", after="plain"):
        return self.writer.confirm(self.writer.prepare(action,before),after)

    def hold(self):
        result = self.verify()
        self.assertEqual(result.status,"HOLD")
        self.assertEqual(result.records,())
        self.assertIsNone(result.head)
        return result

    def blocked_writer(self):
        with self.assertRaises(j.Hold):
            self.writer.prepare("observe","plain")

    def change_db(self, sql, args=()):
        with closing(sqlite3.connect(self.root/j.DB)) as c:
            c.execute(sql,args)
            c.commit()

    def test_empty_genesis_and_manifest(self):
        result = self.verify()
        self.assertEqual(result.status,"VERIFIED-LOCAL-SYNTHETIC")
        self.assertEqual(result.head,j.genesis(j.manifest(SESSION)))
        self.assertEqual(result.records,())
        self.assertEqual(j.audit(self.root,OTHER).status,"HOLD")

    def test_durable_intent_is_not_experience(self):
        self.writer.prepare("observe","plain")
        self.hold()
        with closing(sqlite3.connect(self.root/j.DB)) as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM pending").fetchone(),(1,))
            self.assertEqual(c.execute("SELECT COUNT(*) FROM experience").fetchone(),(0,))

    def test_synthetic_local_receipt_persisted_after_close(self):
        r = self.commit()
        self.writer.close()
        self.assertEqual(self.verify(r.head).records,(r,))
        self.assertEqual((self.root/j.RECEIPTS/"0001.json").stat().st_mode & 0o777,0o600)
        self.blocked_writer()

    def test_chain_two_synthetic_records(self):
        a = self.commit()
        b = self.commit("switch","plain","marked")
        self.assertEqual(b.prior_head,a.head)
        self.assertEqual((a.ordinal,b.ordinal),(1,2))
        self.assertEqual(self.verify(b.head).records,(a,b))

    def test_invalid_action_stops_without_intent(self):
        with self.assertRaises(j.Hold):
            self.writer.prepare("shell","plain")
        self.blocked_writer()
        self.assertFalse(self.verify().records)

    def test_invalid_observation_stops(self):
        with self.assertRaises(j.Hold):
            self.writer.prepare("observe","hidden")
        self.blocked_writer()

    def test_duplicate_prepare_stops_and_preserves_pending(self):
        i = self.writer.prepare("observe","plain")
        before = snapshot(self.root)
        with self.assertRaises(j.Hold):
            self.writer.prepare("switch","marked")
        self.assertEqual(snapshot(self.root),before)
        with self.assertRaises(j.Hold):
            self.writer.confirm(i,"plain")
        self.hold()

    def test_forged_intent_rejected(self):
        i = self.writer.prepare("observe","plain")
        with self.assertRaises(j.Hold):
            self.writer.confirm(replace(i,ordinal=True),"plain")
        self.hold()
        self.blocked_writer()

    def test_invalid_after_never_commits(self):
        i = self.writer.prepare("observe","plain")
        with self.assertRaises(j.Hold):
            self.writer.confirm(i,"hidden")
        self.hold()
        self.blocked_writer()

    def test_duplicate_confirm_never_counts_twice(self):
        i = self.writer.prepare("observe","plain")
        r = self.writer.confirm(i,"plain")
        before = snapshot(self.root)
        with self.assertRaises(j.Hold):
            self.writer.confirm(i,"plain")
        self.assertEqual(snapshot(self.root),before)
        self.assertEqual(self.verify(r.head).records,(r,))
        self.blocked_writer()

    def test_interrupt_stops_with_pending(self):
        i = self.writer.prepare("observe","plain")
        self.writer.interrupt()
        self.hold()
        with self.assertRaises(j.Hold):
            self.writer.confirm(i,"plain")

    def test_step_ceiling(self):
        # 64 independently constructed synthetic records, not a trajectory or learner.
        for n in range(j.MAX_STEPS):
            r = self.commit()
            self.assertEqual(r.ordinal,n+1)
        self.blocked_writer()
        self.assertEqual(len(self.verify().records),j.MAX_STEPS)

    def test_existing_directory_no_overwrite(self):
        before = snapshot(self.root)
        with self.assertRaises(FileExistsError):
            j.SyntheticJournal.create(self.root,SESSION)
        self.assertEqual(snapshot(self.root),before)

    def test_wrong_session_rejected_before_path_creation(self):
        path = self.root.parent/"foreign"
        for invalid in ("pilot-v2","EXP-F02-SYNTHETIC-",1,True):
            with self.subTest(invalid=invalid),self.assertRaises(j.Hold):
                j.SyntheticJournal.create(path,invalid)
            self.assertFalse(path.exists())

    def test_audit_no_mutation(self):
        r = self.commit()
        self.writer.close()
        before = snapshot(self.root)
        self.assertEqual(self.verify(r.head).records,(r,))
        self.assertEqual(snapshot(self.root),before)

    def test_db_payload_tamper(self):
        self.commit()
        self.change_db("UPDATE experience SET payload=? WHERE ordinal=1",("{}",))
        self.hold()
        self.blocked_writer()

    def test_db_head_tamper(self):
        self.commit()
        self.change_db("UPDATE experience SET head=? WHERE ordinal=1",("0"*64,))
        self.hold()

    def test_missing_receipt(self):
        self.commit()
        (self.root/j.RECEIPTS/"0001.json").unlink()
        self.hold()

    def test_receipt_tampering(self):
        self.commit()
        p = self.root/j.RECEIPTS/"0001.json"
        p.write_bytes(p.read_bytes()+b" ")
        self.hold()

    def test_extra_receipt_stops(self):
        p = self.root/j.RECEIPTS/"0001.json"
        p.write_bytes(b"synthetic extra")
        p.chmod(0o600)
        self.hold()

    def test_schema_injection_stops(self):
        self.change_db("CREATE TABLE extra(x INTEGER)")
        self.hold()

    def test_missing_db_never_created_by_audit(self):
        self.writer.close()
        (self.root/j.DB).unlink()
        self.hold()
        self.assertFalse((self.root/j.DB).exists())

    def test_sidecar_is_preserved_and_stops(self):
        p = self.root/(j.DB+"-journal")
        p.write_bytes(b"synthetic hot-journal marker")
        before = snapshot(self.root)
        self.hold()
        self.assertEqual(snapshot(self.root),before)

    def test_receipt_symlink_rejected(self):
        self.commit()
        p = self.root/j.RECEIPTS/"0001.json"
        outside = self.root.parent/"outside"
        p.rename(outside)
        p.symlink_to(outside)
        self.hold()

    def test_receipt_hardlink_rejected(self):
        self.commit()
        p = self.root/j.RECEIPTS/"0001.json"
        os.link(p,self.root.parent/"outside")
        self.hold()

    def test_shared_directory_rejected(self):
        self.root.chmod(0o755)
        self.hold()
        self.root.chmod(0o700)

    def test_expected_head_detects_joint_rollback_but_no_anchor_cannot(self):
        first = self.commit()
        restored = self.root.parent/"restored"
        shutil.copytree(self.root,restored)
        second = self.commit("switch","plain","marked")
        self.assertEqual(j.audit(restored,SESSION).head,first.head)
        self.assertEqual(j.audit(restored,SESSION,expected_head=second.head).status,"HOLD")

    def test_create_failure_preserves_root_and_no_retry(self):
        root = self.root.parent/"failed-create"
        with patch.object(j,"connect",side_effect=OSError("synthetic create error")):
            with self.assertRaises(OSError):
                j.SyntheticJournal.create(root,SESSION)
        self.assertTrue(root.exists())
        self.assertEqual(j.audit(root,SESSION).status,"HOLD")
        with self.assertRaises(FileExistsError):
            j.SyntheticJournal.create(root,SESSION)

    def test_receipt_partial_write_preserved(self):
        i = self.writer.prepare("observe","plain")
        real_write = os.write
        calls = 0
        def fail(fd,data):
            nonlocal calls
            calls += 1
            if calls == 1:
                return real_write(fd,data[:5])
            raise OSError("synthetic partial write")
        with patch.object(j.os,"write",side_effect=fail):
            with self.assertRaises(OSError):
                self.writer.confirm(i,"plain")
        self.assertEqual((self.root/j.RECEIPTS/"0001.json").stat().st_size,5)
        self.hold()
        self.blocked_writer()

    def test_receipt_sync_failure_stops(self):
        i = self.writer.prepare("observe","plain")
        with patch.object(j.os,"fsync",side_effect=OSError("synthetic fsync failure")):
            with self.assertRaises(OSError):
                self.writer.confirm(i,"plain")
        self.hold()
        self.blocked_writer()

    def test_keyboardinterrupt_after_confirmation_commit(self):
        i = self.writer.prepare("observe","plain")
        def stop(label):
            if label == "experience-after-commit":
                raise KeyboardInterrupt
        with patch.object(j,"_checkpoint",side_effect=stop):
            with self.assertRaises(KeyboardInterrupt):
                self.writer.confirm(i,"plain")
        self.hold()
        self.blocked_writer()

    def test_lost_return_after_final_commit_no_resume(self):
        i = self.writer.prepare("observe","plain")
        def stop(label):
            if label == "finalize-after-commit":
                raise OSError("synthetic return lost")
        with patch.object(j,"_checkpoint",side_effect=stop):
            with self.assertRaises(OSError):
                self.writer.confirm(i,"plain")
        self.blocked_writer()
        # Durable local data can be complete even when the caller never got a receipt.
        self.assertEqual(len(self.verify().records),1)
        self.writer.close()
        with self.assertRaises(FileExistsError):
            j.SyntheticJournal.create(self.root,SESSION)

    def test_oversized_receipt_rejected(self):
        self.commit()
        p = self.root/j.RECEIPTS/"0001.json"
        p.write_bytes(b"x"*(j.MAX_RECEIPT_BYTES+1))
        self.hold()

    def test_pending_does_not_expose_prior_records_for_learning(self):
        r = self.commit()
        self.writer.prepare("switch","plain")
        self.hold()
        self.assertTrue((self.root/j.RECEIPTS/"0001.json").exists())
        self.assertEqual(self.verify(r.head).status,"HOLD")

    def test_oversized_database_rejected_before_open(self):
        self.writer.close()
        with open(self.root/j.DB,"ab") as f:
            f.truncate(j.MAX_DB_BYTES+1)
        self.hold()

    def test_preexisting_receipt_not_overwritten(self):
        i = self.writer.prepare("observe","plain")
        existing = self.root/j.RECEIPTS/"0001.json"
        existing.write_bytes(b"synthetic conflicting receipt")
        existing.chmod(0o600)
        with self.assertRaises(j.Hold):
            self.writer.confirm(i,"plain")
        self.assertEqual(existing.read_bytes(),b"synthetic conflicting receipt")
        self.hold()

    def test_parent_not_private_denied(self):
        parent = self.root.parent/"shared"
        parent.mkdir(mode=0o755)
        parent.chmod(0o755)
        with self.assertRaises(j.Hold):
            j.SyntheticJournal.create(parent/"fresh",SESSION)
        self.assertFalse((parent/"fresh").exists())

    def test_schema_metadata_mismatch(self):
        self.change_db("UPDATE metadata SET manifest=?",(j.canonical(j.manifest(OTHER)),))
        self.hold()

    def test_foreign_writer_thread_stops(self):
        import threading
        before = snapshot(self.root)
        results = []
        def attempt():
            try:
                self.writer.prepare("observe","plain")
            except j.Hold:
                results.append("held")
        thread = threading.Thread(target=attempt)
        thread.start()
        thread.join(timeout=5)
        self.assertFalse(thread.is_alive())
        self.assertEqual(results,["held"])
        self.assertEqual(snapshot(self.root),before)
        self.blocked_writer()

class CrashTests(unittest.TestCase):
    def test_actual_process_exit_at_persistence_boundaries(self):
        script = """
import os, sys
from pathlib import Path
import journal as j
def checkpoint(label):
    if label == sys.argv[2]:
        os._exit(73)
j._checkpoint = checkpoint
w = j.SyntheticJournal.create(Path(sys.argv[1]), "EXP-F02-SYNTHETIC-TEST")
i = w.prepare("observe", "plain")
w.confirm(i, "plain")
raise SystemExit(99)
"""
        stages = ("intent-before-commit","intent-after-commit","experience-before-commit",
                  "experience-after-commit","receipt-created","receipt-written-before-sync",
                  "receipt-after-sync","finalize-before-commit","finalize-after-commit","before-return")
        for stage in stages:
            with self.subTest(stage=stage),tempfile.TemporaryDirectory() as work:
                root = Path(work)/"fresh"
                result = subprocess.run([sys.executable,"-B","-W","error::ResourceWarning","-c",
                                         script,str(root),stage],cwd=Path(__file__).parent,
                                        capture_output=True,timeout=10)
                self.assertEqual(result.returncode,73,result.stderr)
                before = snapshot(root)
                audited = j.audit(root,SESSION)
                if stage in ("finalize-after-commit","before-return"):
                    self.assertEqual(audited.status,"VERIFIED-LOCAL-SYNTHETIC")
                    self.assertEqual(len(audited.records),1)
                else:
                    self.assertEqual(audited.status,"HOLD",audited)
                    self.assertEqual(audited.records,())
                self.assertEqual(snapshot(root),before)
                with self.assertRaises(FileExistsError):
                    j.SyntheticJournal.create(root,SESSION)

    def test_cli_and_forged_approval_never_launch(self):
        callback = Mock()
        with self.assertRaises(j.Hold):
            j.launch(authorized=True,callback=callback)
        callback.assert_not_called()
        p = subprocess.run([sys.executable,"-B",str(Path(j.__file__).resolve()),"--pilot"],
                           capture_output=True,timeout=5)
        self.assertEqual(p.returncode,2)
        self.assertIn(b"EXP-G03 NOT AUTHORIZED",p.stderr)

if __name__ == "__main__":
    unittest.main()
