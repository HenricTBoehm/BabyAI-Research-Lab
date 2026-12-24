"""Synthetic journal, protocol, cap and watchdog fixtures; no environment dispatch."""
import hashlib,io,os,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch,Mock
import controller as c
import protocol as p
H=c.Harness()
TOKEN="a"*64; BIND="b"*64

class ProtocolTests(unittest.TestCase):
    def test_static_fixture_script(self):
        with patch.object(H.fixture,"_transition_spec",side_effect=AssertionError("not allowed")):
            c.validate_script(H.fixture,p)
        self.assertEqual(len(p.SCRIPT),8)
    def test_illegal_observe_transition(self):
        with patch.object(p,"SCRIPT",(("plain","observe","marked"),)+p.SCRIPT[1:]),self.assertRaises(c.Hold):
            c.validate_script(H.fixture,p)
    def test_exact_requests(self):
        for n in range(9):
            req=p.request(TOKEN,BIND,n,"VERIFY-PREFIX")
            self.assertEqual(p.parse(p.encode(req)),req)
    def test_invalid_requests(self):
        for n,kind in ((9,"VERIFY-PREFIX"),(True,"PROPOSE"),(8,"PROPOSE"),(0,"EXPLORE")):
            with self.subTest(n=n,kind=kind),self.assertRaises(p.Hold): p.request(TOKEN,BIND,n,kind)
    def test_wrong_prefix(self):
        req=p.request(TOKEN,BIND,1,"VERIFY-PREFIX"); req["prefix"][0][2]="marked"
        with self.assertRaises(p.Hold): p.parse(p.encode(req))
    def test_wrong_response(self):
        req=p.request(TOKEN,BIND,3,"VERIFY-PREFIX")
        with self.assertRaises(p.Hold): p.verify_response(p.encode({**p.expected(req),"steps":4}),req)
    def test_wrong_binding(self):
        req=p.request(TOKEN,BIND,0,"PROPOSE")
        with self.assertRaises(p.Hold): p.verify_response(p.encode({**p.expected(req),"binding":"c"*64}),req)
    def test_independent_model_chain(self):
        rec=p.records(TOKEN,8); state,action=p.reference(TOKEN,8)
        self.assertEqual(state["head"],rec[-1][1]);self.assertEqual(state["steps"],8);self.assertIsNone(action)
        self.assertEqual(sum(sum(cell["counts"])-3 for cell in state["cells"]),8)
    def test_pure_learner_exact_replay(self):
        path=H.h.g.F03/"learner.py"
        l=H.h.c.load(path,H.h.prior,"_test_f05_learner")
        m=p.manifest(TOKEN); s=l.initial(p.digest(m),p.digest(["F02-GENESIS",m]))
        for n,(payload,head) in enumerate(p.records(TOKEN,8),1):
            i=payload["intent"]
            same,reply=l.handle(s,l.proposal_frame(s,i["before"]))
            self.assertIs(same,s); self.assertEqual(l.decode(reply)["action"],i["action"])
            s,_=l.handle(s,l.committed_frame(s,n,i["action"],i["before"],payload["after"],i["identity"],head))
            self.assertEqual(s.fingerprint(),p.digest(p.reference(TOKEN,n)[0]))

class SessionTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.root=Path(t.name); raw=b'{"synthetic":true}\n'
        c.write_new(H.j,self.root/"session-manifest.json",raw)
        self.s=c.Session(H.j,p,self.root,TOKEN,time.monotonic()+10,hashlib.sha256(raw).hexdigest())
        self.writer=H.j.SyntheticJournal.create(self.s.jroot,self.s.session); self.addCleanup(self.writer.close)
        self.s.state="READY"
    def step(self):
        self.s.begin(); gate=c.Gate(self.s,"PROPOSE")
        req=gate.request(TOKEN); gate.authorize_send(); gate.verify_response(p.encode(p.expected(req)),req)
        self.s.commit(self.writer,p.expected(req)["action"])
        gate=c.Gate(self.s,"VERIFY-PREFIX"); req=gate.request(TOKEN)
        gate.authorize_send(); gate.verify_response(p.encode(p.expected(req)),req)
        self.s.finish_step(gate.accepted)
    def test_eight_and_ninth_refused(self):
        for _ in range(8): self.step()
        self.assertEqual((self.s.attempts,self.s.completed,self.s.n),(8,8,8))
        with self.assertRaises(c.Hold): self.s.begin()
        self.assertFalse((self.root/"attempt-09.json").exists())
        self.assertEqual(len(self.s.audit().records),8)
    def test_wrong_action_no_commit(self):
        self.s.begin()
        with self.assertRaises(c.Hold): self.s.commit(self.writer,"switch")
        self.assertEqual(len(self.s.audit().records),0)
    def test_wrong_action_type(self):
        self.s.begin()
        with self.assertRaises(c.Hold): self.s.commit(self.writer,True)
    def test_wrong_response_no_checkpoint(self):
        self.s.begin(); self.s.commit(self.writer,"observe")
        with self.assertRaises(c.Hold): self.s.finish_step("0"*64)
        self.assertFalse((self.root/"checkpoint-01.json").exists())
        self.assertEqual(len(self.s.audit().records),1)
    def test_prior_checkpoint_tamper(self):
        self.step(); (self.root/"checkpoint-01.json").write_bytes(b"tamper")
        with self.assertRaises(c.Hold): self.s.begin()
        self.assertEqual(self.s.attempts,1)
    def test_attempt_receipt_no_overwrite(self):
        (self.root/"attempt-01.json").write_bytes(b"existing")
        with self.assertRaises(FileExistsError): self.s.begin()
        self.assertEqual((self.root/"attempt-01.json").read_bytes(),b"existing")
    def test_receipt_missing_before_send(self):
        self.step(); self.s.begin(); gate=c.Gate(self.s,"PROPOSE")
        gate.request(TOKEN)
        (self.s.jroot/H.j.RECEIPTS/"0001.json").unlink()
        with self.assertRaises(c.Hold): gate.authorize_send()
        self.assertFalse(gate.issued)
    def test_stale_response(self):
        self.s.begin(); gate=c.Gate(self.s,"PROPOSE"); req=gate.request(TOKEN)
        with self.assertRaises(c.Hold): gate.verify_response(p.encode(p.expected(req)),req)
    def test_no_repeat_issue(self):
        self.s.begin(); gate=c.Gate(self.s,"PROPOSE");gate.authorize_send()
        with self.assertRaises(c.Hold): gate.authorize_send()
    def test_time_bound(self):
        self.s.deadline=time.monotonic()-1
        with self.assertRaises(c.Hold): self.s.begin()
    def test_output_bound(self):
        with open(self.root/"oversize","wb") as file: file.truncate(p.OUTPUT+1)
        with self.assertRaises(c.Hold): self.s.begin()
    def test_manifest_tamper(self):
        (self.root/"session-manifest.json").write_bytes(b"tamper")
        with self.assertRaises(c.Hold): self.s.begin()
    def test_fault_after_commit_no_checkpoint(self):
        self.s.begin()
        def fault(label):
            if label=="before-return": raise OSError("lost return")
        with patch.object(H.j,"_checkpoint",fault),self.assertRaises(OSError): self.s.commit(self.writer,"observe")
        self.assertFalse((self.root/"checkpoint-01.json").exists())
        self.assertEqual(self.s.completed,0)
    def test_hold_absorbing(self):
        self.s.hold()
        with self.assertRaises(c.Hold): self.s.begin()

class SupervisorTests(unittest.TestCase):
    def test_external_deadline(self):
        with tempfile.TemporaryDirectory() as d:
            with patch.object(H,"qualify",side_effect=lambda *a:time.sleep(10)),self.assertRaises(c.Hold):
                c.supervise(H,Path(d),seconds=.15)
    def test_external_output_cap(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            def fixture(*args):
                with open(root/"large","wb") as f: f.truncate(p.OUTPUT+1)
                time.sleep(10)
            with patch.object(H,"qualify",side_effect=fixture),self.assertRaises(c.Hold):
                c.supervise(H,root,seconds=2)
    def test_external_zero_exit(self):
        with tempfile.TemporaryDirectory() as d,patch.object(H,"qualify",return_value=None):
            c.supervise(H,Path(d),seconds=2)
class ContractTests(unittest.TestCase):
    def test_pins(self): self.assertEqual(len(c.pinned()),4)
    def test_launch_refusal(self):
        cb=Mock()
        with self.assertRaises(c.Hold): c.launch(authorized=True,callback=cb)
        cb.assert_not_called()
    def test_cli_no_fallback(self):
        for args in ([],["--pilot"],["--verify-development-only","--other"]):
            with patch.object(c.sys,"argv",["controller.py",*args]),patch.object(c,"verify") as v,patch("sys.stderr",new=io.StringIO()):
                self.assertEqual(c.main(),2);v.assert_not_called()

if __name__=="__main__": unittest.main()
