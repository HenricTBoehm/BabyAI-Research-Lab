"""Private synthetic journal/checkpoint fault fixtures; no exploration."""
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch,Mock
import controller as c
import checkpoint as cp

H=c.Harness()
TOKEN="a"*64
class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.gate=H.c.CommitGate(H.j,H.p,self.root/"journal",TOKEN)
        self.gate.commit()
    def complete_fixture(self,gate=None):
        # Synthetic transport double: real closed journal, exact fixed reply.
        gate=gate or self.gate
        gate.authorize_send()
        gate.verify_response(H.p.encode(H.p.response(gate.req,H.p.expected_update(gate.req))),gate.req)
        gate.complete()
    def publish(self):
        self.complete_fixture()
        return cp.publish(H.j,H.p,self.gate,self.root)
    def reopen(self,anchor):
        return cp.reopen(H.j,H.p,self.gate,self.root,anchor)
    def test_persistent_model_exact(self):
        anchor=self.publish()
        value=self.reopen(anchor)
        self.assertEqual(value["model_sha256"],H.p.model_hash(self.gate.req,True))
        self.assertEqual(value["model"]["cells"][0],{"counts":[1,2,1],"losses":[[2,3]]})
        self.assertEqual(value["model"]["steps"],1)
        self.assertEqual((self.root/cp.NAME).stat().st_mode & 0o777,0o600)
    def test_requires_completed_exchange(self):
        with self.assertRaises(cp.Hold): cp.publish(H.j,H.p,self.gate,self.root)
        self.assertFalse((self.root/cp.NAME).exists())
    def test_result_without_completion_denied(self):
        self.gate.authorize_send()
        self.gate.verify_response(H.p.encode(H.p.response(self.gate.req,H.p.expected_update(self.gate.req))),self.gate.req)
        with self.assertRaises(cp.Hold): cp.publish(H.j,H.p,self.gate,self.root)
    def test_no_overwrite(self):
        anchor=self.publish()
        with self.assertRaises(cp.Hold): cp.publish(H.j,H.p,self.gate,self.root)
        self.assertEqual(hashlib.sha256((self.root/cp.NAME).read_bytes()).hexdigest(),anchor)
    def test_wrong_anchor(self):
        self.publish()
        with self.assertRaises(cp.Hold): self.reopen("0"*64)
    def test_missing_anchor(self):
        self.publish()
        with self.assertRaises(cp.Hold): self.reopen(None)
    def test_modified_bytes(self):
        anchor=self.publish()
        (self.root/cp.NAME).write_bytes(b"tamper")
        with self.assertRaises(cp.Hold): self.reopen(anchor)
    def test_forged_new_anchor_not_enough(self):
        anchor=self.publish()
        value=self.reopen(anchor); value["model"]["steps"]=2
        raw=H.p.canonical(value)+b"\n"
        (self.root/cp.NAME).write_bytes(raw)
        with self.assertRaises(cp.Hold): self.reopen(hashlib.sha256(raw).hexdigest())
    def test_receipt_missing(self):
        anchor=self.publish()
        (self.root/"journal"/H.j.RECEIPTS/"0001.json").unlink()
        with self.assertRaises(H.c.Hold): self.reopen(anchor)
    def test_ambiguous_pending_denied(self):
        anchor=self.publish()
        (self.root/cp.PENDING).write_bytes(b"partial")
        with self.assertRaises(cp.Hold): self.reopen(anchor)
    def test_unsafe_permissions_denied(self):
        anchor=self.publish()
        (self.root/cp.NAME).chmod(0o644)
        with self.assertRaises(H.j.Hold): self.reopen(anchor)
    def test_symlink_denied(self):
        anchor=self.publish()
        file=self.root/cp.NAME
        raw=file.read_bytes(); file.unlink()
        (self.root/"other").write_bytes(raw)
        file.symlink_to(self.root/"other")
        with self.assertRaises(cp.Hold): self.reopen(anchor)
    def test_fresh_replay_gate_no_writer(self):
        anchor=self.publish()
        with patch.object(H.j.SyntheticJournal,"create",side_effect=AssertionError("writer forbidden")):
            g=c.replay_gate(H,self.gate,self.root,anchor)
            self.complete_fixture(g)
        self.assertEqual(g.accepted,self.gate.accepted)
        self.assertEqual(g._audit(),self.gate.snapshot)
    def test_failed_original_no_replay(self):
        anchor=self.publish(); self.gate.hold()
        with self.assertRaises(c.Hold): c.replay_gate(H,self.gate,self.root,anchor)
    def test_checkpoint_fault_boundaries(self):
        for n,label in enumerate(("created","written","file-synced","linked","unlinked","dir-synced")):
            root=self.root.parent/("unused") # use private sibling under temp
            with tempfile.TemporaryDirectory() as d:
                root=Path(d); gate=H.c.CommitGate(H.j,H.p,root/"journal",TOKEN)
                gate.commit(); self.complete_fixture(gate)
                def fault(current):
                    if current==label: raise OSError("injected checkpoint fault")
                with self.subTest(label=label),patch.object(cp,"_checkpoint",fault),self.assertRaises(OSError):
                    cp.publish(H.j,H.p,gate,root)
                self.assertEqual(gate._audit(),gate.snapshot)
                self.assertTrue((root/cp.PENDING).exists() or (root/cp.NAME).exists())
                with self.assertRaises(cp.Hold): cp.publish(H.j,H.p,gate,root)

class ProcessTests(unittest.TestCase):
    def test_pidfd_exact_exit(self):
        proc=subprocess.Popen([sys.executable,"-I","-S","-B","-c","import time; time.sleep(10)"],
                              start_new_session=True)
        obs=c.ObservedTree()
        try:
            obs.fds[proc.pid]=os.pidfd_open(proc.pid,0); obs.leaf=proc.pid
            self.assertFalse(c.exited(obs.fds[proc.pid]))
            H.f.cleanup(proc)
            obs.verify_exit()
            self.assertTrue(c.exited(obs.fds[proc.pid]))
        finally:
            obs.close()
            if proc.poll() is None: proc.kill(); proc.wait()
    def test_tree_contains_spawn(self):
        proc=subprocess.Popen([sys.executable,"-I","-S","-B","-c","import time; time.sleep(10)"],
                              start_new_session=True)
        try:
            self.assertIn(proc.pid,c.tree(os.getpid()))
        finally: proc.kill(); proc.wait()
    def test_missing_leaf_denied(self):
        obs=c.ObservedTree()
        with self.assertRaises(c.Hold): obs.verify_exit()
    def test_fault_contracts(self):
        self.assertEqual(len(c.FAULTS),5)
        self.assertEqual(c.FAULTS["after-result"][0],"RESULT")

class ContractTests(unittest.TestCase):
    def test_pins(self): self.assertEqual(len(c.pinned()),3)
    def test_release_refusal(self):
        cb=Mock()
        with self.assertRaises(c.Hold): c.launch(authorized=True,callback=cb)
        cb.assert_not_called()
        for args in ([],["--pilot"],["--verify-development-only","--other"]):
            with patch.object(c.sys,"argv",["controller.py",*args]),patch.object(c,"verify") as v,patch("sys.stderr",new=io.StringIO()):
                self.assertEqual(c.main(),2); v.assert_not_called()
    def test_no_retry(self):
        with patch.object(c.sys,"argv",["controller.py","--verify-development-only"]),patch.object(c,"verify",side_effect=c.Hold("fault")) as v,patch("sys.stderr",new=io.StringIO()):
            self.assertEqual(c.main(),2); v.assert_called_once_with()
    def test_worker_direct_denied(self):
        self.assertEqual(subprocess.run([sys.executable,"-I","-S","-B",str(c.BASE/"fault_worker.py")],
                    capture_output=True,timeout=2).returncode,2)

if __name__=="__main__": unittest.main()
