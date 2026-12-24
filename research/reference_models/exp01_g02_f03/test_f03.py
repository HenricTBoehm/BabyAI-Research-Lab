"""Real local journal faults and fixed synthetic anonymous-pipe fixtures."""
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
import protocol as p

TOKEN="a"*64
REQ=p.request(TOKEN)
RESULT=p.response(REQ,p.expected_update(REQ))
SOURCES=c.pinned()
j=c.load(c.JOURNAL,SOURCES,"_test_f03_journal")
f=c.load(c.F02,SOURCES,"_test_f03_transport")

class ProtocolTests(unittest.TestCase):
    def test_exact_commit(self):
        self.assertEqual(p.parse_request(p.encode(REQ)),REQ)
        self.assertLessEqual(len(p.encode(REQ)),p.MAX_FRAME+1)
    def test_manifest_and_head_binding(self):
        m=j.manifest(p.journal_session(TOKEN))
        i=j.make_intent(m,1,j.genesis(m),"observe","plain")
        payload,head=j.make_record(i,"marked")
        self.assertEqual((payload,head),(REQ["payload"],REQ["head"]))
    def test_invalid_commit(self):
        for change in ({"seq":True},{"seq":2},{"scope":"PILOT"},{"kind":"EXECUTE"},
                       {"head":"0"*64},{"extra":1},{"session":"x"*64},
                       {"payload":{**REQ["payload"],"after":"textured"}}):
            with self.subTest(change=change),self.assertRaises(p.Hold):
                p.parse_request(p.encode({**REQ,**change}))
    def test_malformed(self):
        for raw in (b"",b"{} ",b"[]\n",b'{"x":1,"x":1}\n',b"\xff\n",b"x"*2049+b"\n"):
            with self.subTest(raw=raw[:20]),self.assertRaises(p.Hold): p.decode(raw)
    def test_update_exact(self):
        p.verify_response(p.encode(RESULT),REQ)
        self.assertNotEqual(p.model_hash(REQ,False),p.model_hash(REQ,True))
    def test_result_mutations(self):
        for change in ({"seq":True},{"session":"b"*64},{"request_sha256":"0"*64},
                       {"steps":0},{"steps":True},{"update":{**p.expected_update(REQ),"model_hash":"0"*64}},
                       {"update":{**p.expected_update(REQ),"brier_before":[1,3]}}):
            with self.subTest(change=change),self.assertRaises(p.Hold):
                p.verify_response(p.encode({**RESULT,**change}),REQ)

class GateTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/"journal"
        self.gate=c.CommitGate(j,p,self.root,TOKEN)
    def test_actual_commit_closed_audit(self):
        self.gate.commit()
        self.assertEqual(self.gate.state,"COMMITTED")
        a=j.audit(self.root,self.gate.session,expected_head=REQ["head"])
        self.assertEqual((a.status,len(a.records)),("VERIFIED-LOCAL-SYNTHETIC",1))
        self.assertEqual(self.gate.request(TOKEN),REQ)
        self.gate.authorize_send()
        self.gate.verify_response(p.encode(RESULT),REQ)
        self.gate.complete()
        self.assertEqual(self.gate.state,"COMPLETE")
    def test_uncommitted_denied(self):
        with self.assertRaises(c.Hold): self.gate.request(TOKEN)
        self.assertEqual(self.gate.state,"HOLD")
        self.assertFalse(self.root.exists())
    def test_no_send_without_commit(self):
        with self.assertRaises(c.Hold): self.gate.authorize_send()
        self.assertEqual(self.gate.state,"HOLD")
    def test_no_repeat_commit(self):
        self.gate.commit()
        with self.assertRaises(c.Hold): self.gate.commit()
        self.assertEqual(self.gate.state,"HOLD")
    def test_no_repeat_issue(self):
        self.gate.commit(); self.gate.authorize_send()
        with self.assertRaises(c.Hold): self.gate.authorize_send()
        self.assertEqual(self.gate.state,"HOLD")
    def test_response_before_issue(self):
        self.gate.commit()
        with self.assertRaises(c.Hold): self.gate.verify_response(p.encode(RESULT),REQ)
        self.assertEqual(self.gate.state,"HOLD")
    def test_receipt_missing_before_send(self):
        self.gate.commit(); (self.root/j.RECEIPTS/"0001.json").unlink()
        with self.assertRaises(c.Hold): self.gate.authorize_send()
        self.assertEqual(self.gate.state,"HOLD")
    def test_receipt_tampering_after_issue(self):
        self.gate.commit(); self.gate.authorize_send()
        (self.root/j.RECEIPTS/"0001.json").write_bytes(b"tamper")
        with self.assertRaises(c.Hold): self.gate.verify_response(p.encode(RESULT),REQ)
        self.assertEqual(self.gate.state,"HOLD")
    def test_tampering_after_result(self):
        self.gate.commit(); self.gate.authorize_send()
        self.gate.verify_response(p.encode(RESULT),REQ)
        (self.root/j.RECEIPTS/"0001.json").write_bytes(b"tamper")
        with self.assertRaises(c.Hold): self.gate.complete()
        self.assertEqual(self.gate.state,"HOLD")
    def test_forged_receipt_no_database_commit(self):
        i=REQ["payload"]["intent"]
        fake=j.Receipt(1,i["manifest"],i["identity"],i["prior_head"],"marked",REQ["head"])
        with patch.object(j.SyntheticJournal,"confirm",return_value=fake),self.assertRaises(c.Hold):
            self.gate.commit()
        self.assertEqual(self.gate.state,"HOLD")
        self.assertEqual(j.audit(self.root,self.gate.session).status,"HOLD")
    def test_lost_return_after_final_commit_denied(self):
        def fault(label):
            if label=="before-return": raise KeyboardInterrupt
        with patch.object(j,"_checkpoint",fault),self.assertRaises(KeyboardInterrupt):
            self.gate.commit()
        self.assertEqual(self.gate.state,"HOLD")
        self.assertEqual(j.audit(self.root,self.gate.session,expected_head=REQ["head"]).status,"VERIFIED-LOCAL-SYNTHETIC")
        with self.assertRaises(c.Hold): self.gate.authorize_send()
    def test_pending_fault_boundaries(self):
        for n,label in enumerate(("intent-before-commit","intent-after-commit","experience-before-commit",
                "experience-after-commit","receipt-created","receipt-written-before-sync","receipt-after-sync",
                "finalize-before-commit","finalize-after-commit")):
            root=Path(self.temp.name)/f"fault-{n}"
            gate=c.CommitGate(j,p,root,TOKEN)
            def fault(current):
                if current==label: raise OSError("synthetic fault")
            with self.subTest(label=label),patch.object(j,"_checkpoint",fault),self.assertRaises(OSError):
                gate.commit()
            self.assertEqual(gate.state,"HOLD")
            with self.assertRaises(c.Hold): gate.authorize_send()
            self.assertTrue(root.exists())
    def test_rollback_to_genesis_denied(self):
        self.gate.commit()
        # Separate valid genesis journal; replace both evidence files while closed.
        other=Path(self.temp.name)/"other"
        with j.SyntheticJournal.create(other,self.gate.session): pass
        (self.root/j.DB).write_bytes((other/j.DB).read_bytes())
        (self.root/j.RECEIPTS/"0001.json").unlink()
        with self.assertRaises(c.Hold): self.gate.authorize_send()
        self.assertEqual(self.gate.state,"HOLD")

class FakeReport:
    MARKERS={"a"}
    @staticmethod
    def validate_report(code,stdout):
        if code!=0 or stdout!="PASS a\nF01 SYNTHETIC PROBE COMPLETE\n": raise c.Hold("bad readiness")
PRE=b"PASS a\nF01 SYNTHETIC PROBE COMPLETE\n"+f.READY
class PipeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.gate=c.CommitGate(j,p,Path(self.temp.name)/"journal",TOKEN)
        self.gate.commit()
    def exchange(self,body,timeout=2):
        script=("import os,sys,time\n"+f"os.write(1,{PRE!r})\n"+
                "data=sys.stdin.buffer.read()\n"+f"assert data=={p.encode(REQ)!r}\n"+body)
        proc=subprocess.Popen([sys.executable,"-I","-S","-B","-c",script],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
            start_new_session=True,bufsize=0)
        try:
            try: out=f.exchange(proc,self.gate,c.ReadyGate(FakeReport,self.gate),TOKEN,timeout)
            finally: f.cleanup(proc)
            self.gate.complete()
            return out
        except BaseException:
            self.gate.hold(); raise
    def test_real_pipe_with_real_commit(self):
        _,digest=self.exchange(f"os.write(1,{p.encode(RESULT)!r})")
        self.assertEqual(digest,p.digest(REQ))
        self.assertEqual(self.gate.state,"COMPLETE")
    def test_no_write_when_receipt_missing(self):
        (self.gate.root/j.RECEIPTS/"0001.json").unlink()
        with patch.object(os,"write",wraps=os.write) as w,self.assertRaises(c.Hold):
            self.exchange("pass")
        w.assert_not_called()
        self.assertEqual(self.gate.state,"HOLD")
    def test_no_write_if_tampered_at_ready(self):
        orig=FakeReport.validate_report
        def tamper(code,stdout):
            orig(code,stdout)
            (self.gate.root/j.RECEIPTS/"0001.json").write_bytes(b"changed")
        with patch.object(FakeReport,"validate_report",side_effect=tamper),patch.object(os,"write",wraps=os.write) as w,self.assertRaises(c.Hold):
            self.exchange("pass")
        w.assert_not_called()
        self.assertEqual(self.gate.state,"HOLD")
    def test_result_nonzero_is_hold(self):
        with self.assertRaises(f.Hold):
            self.exchange(f"os.write(1,{p.encode(RESULT)!r}); sys.exit(7)")
        self.assertEqual(self.gate.state,"HOLD")
    def test_result_deadline_is_hold(self):
        with self.assertRaises(f.Hold):
            self.exchange(f"os.write(1,{p.encode(RESULT)!r}); time.sleep(10)",.2)
        self.assertEqual(self.gate.state,"HOLD")
    def test_wrong_result_is_hold(self):
        with self.assertRaises(p.Hold):
            self.exchange(f"os.write(1,{p.encode({**RESULT,'steps':0})!r})")
        self.assertEqual(self.gate.state,"HOLD")

class ContractTests(unittest.TestCase):
    def test_pins(self):
        self.assertEqual(len(c.pinned()),4)
        self.assertIn(hashlib.sha256(SOURCES[c.BASE/"protocol.py"]).hexdigest(),
                      SOURCES[c.BASE/"worker.py"].decode())
    def test_release_refusal(self):
        cb=Mock()
        with self.assertRaises(c.Hold): c.launch(authorized=True,callback=cb)
        cb.assert_not_called()
        with patch.object(c.sys,"argv",["controller.py"]),patch.object(c,"verify") as v,patch("sys.stderr",new=io.StringIO()):
            self.assertEqual(c.main(),2); v.assert_not_called()
    def test_no_retry(self):
        with patch.object(c.sys,"argv",["controller.py","--verify-development-only"]),patch.object(c,"verify",side_effect=c.Hold("fault")) as v,patch("sys.stderr",new=io.StringIO()):
            self.assertEqual(c.main(),2); v.assert_called_once_with()
    def test_worker_direct_denied(self):
        self.assertEqual(subprocess.run([sys.executable,"-I","-S","-B",str(c.BASE/"worker.py")],
                         capture_output=True,timeout=2).returncode,2)

if __name__=="__main__": unittest.main()
