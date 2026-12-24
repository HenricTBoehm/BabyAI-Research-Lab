"""Fixed synthetic records and mathematical fixtures only; no environment or runner."""
from dataclasses import replace
from fractions import Fraction as Q
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock
import learner as l
import controller as c

SESSION = "EXP-F02-SYNTHETIC-F03-V010-TEST"
OTHER = "EXP-F02-SYNTHETIC-F03-V010-OTHER"

def start():
    return c.initial_model(SESSION)

def commit_frame(s,before="plain",after="marked"):
    p = l.propose(s,before)
    i,r = c.expected(s,SESSION,before,p["action"],after)
    return l.committed_frame(s,r.ordinal,i.action,i.before,r.after,r.intent_id,r.head)

def files(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file()}

class ModelTests(unittest.TestCase):
    def test_uniform_untrained_prior(self):
        s=start()
        self.assertEqual(s.steps,0)
        self.assertTrue(all(c.counts==(1,1,1) and not c.losses for c in s.cells))
        self.assertTrue(all(l.probabilities(c)==(Q(1,3),)*3 for c in s.cells))

    def test_deterministic_tie_and_pure_proposal(self):
        s=start()
        t,reply=l.handle(s,l.proposal_frame(s,"plain"))
        self.assertIs(t,s)
        self.assertEqual(l.decode(reply)["action"],"observe")
        self.assertEqual(l.decode(reply)["scores"],[[1,1]]*3)
        self.assertEqual(l.handle(s,l.proposal_frame(s,"plain")),(t,reply))

    def test_exact_prequential_update(self):
        s=start()
        t,reply=l.handle(s,commit_frame(s))
        result=l.decode(reply)
        self.assertEqual(result["prediction_before"],[[1,3]]*3)
        self.assertEqual(result["prediction_after"],[[1,4],[1,2],[1,4]])
        self.assertEqual(result["brier_before"],[2,3])
        self.assertEqual(t.cells[0].counts,(1,2,1))
        self.assertEqual(t.cells[0].losses,(Q(2,3),))
        self.assertEqual(t.cells[1:],s.cells[1:])
        self.assertEqual(s.steps,0)
        self.assertEqual(t.steps,1)
        self.assertNotEqual(t.fingerprint(),s.fingerprint())

    def test_context_isolated_and_novelty_breaks_tie(self):
        s,_=l.handle(start(),commit_frame(start()))
        self.assertEqual(l.propose(s,"plain")["action"],"explore")
        self.assertEqual(l.propose(s,"textured")["action"],"observe")

    def test_exact_positive_and_negative_progress(self):
        losses=(Q(2,3),Q(3,8),Q(6,25),Q(1,6))
        good=l.Cell((1,5,1),losses)
        bad=l.Cell((1,5,1),tuple(reversed(losses)))
        self.assertEqual(l.progress(good),Q(127,400))
        self.assertEqual(l.progress(bad),-Q(127,400))
        self.assertEqual(l.score(good),Q(127,400)+Q(1,5))
        self.assertEqual(l.score(bad),Q(1,5))
        self.assertEqual(l.progress(l.Cell((1,2,1),(Q(2,3),))),0)

    def test_positive_progress_can_drive_policy(self):
        # Mathematical synthetic state fixture, not a trajectory.
        s=start()
        good=l.Cell((1,5,1),(Q(2,3),Q(3,8),Q(6,25),Q(1,6)))
        visited=l.Cell((3,1,1),(Q(2,3),Q(3,8)))
        t=replace(s,steps=8,cells=(visited,good,visited)+s.cells[3:])
        l.validate_state(t)
        self.assertEqual(l.propose(t,"plain")["action"],"explore")

    def test_state_cap_and_invalid_state(self):
        s=start()
        with self.assertRaises(l.Hold):
            l.handle(replace(s,steps=True),l.proposal_frame(s,"plain"))
        cells=(l.Cell((65,1,1),(Q(0),)*4),)+s.cells[1:]
        t=replace(s,steps=64,cells=cells)
        l.validate_state(t)
        with self.assertRaises(l.Hold):
            l.handle(t,l.proposal_frame(t,"plain"))

    def test_frame_type_size_canonical_and_duplicate_keys(self):
        s=start()
        for bad in ("{}",b"",b"x"*(l.MAX_FRAME+1),b'{"kind":"PROPOSE","kind":"PROPOSE"}',
                    b'{"a": 1}',b'[]',b'{"a":NaN}',b'\xff'):
            with self.subTest(bad=str(bad)[:40]),self.assertRaises(l.Hold):
                l.handle(s,bad)

    def test_unknown_fields_and_hidden_observation_denied(self):
        s=start()
        for key,value in (("path","/synthetic"),("hidden_state",0),("before","private"),("kind","EXECUTE")):
            data=l.decode(l.proposal_frame(s,"plain"))
            data[key]=value
            with self.subTest(key=key),self.assertRaises(l.Hold):
                l.handle(s,l.encode(data))

    def test_ordinal_and_hash_mismatches(self):
        s=start()
        for key,value in (("ordinal",True),("ordinal",2),("manifest","0"*64),
                          ("prior_head","0"*64),("model_hash","0"*64),
                          ("record_head","0"*64),("intent_id","0"*64),
                          ("policy","other"),("scope","PILOT"),("action","switch"),("after","hidden")):
            data=l.decode(commit_frame(s));data[key]=value
            with self.subTest(key=key),self.assertRaises(l.Hold):
                l.handle(s,l.encode(data))

    def test_duplicate_and_foreign_session_frame_denied(self):
        s=start();frame=commit_frame(s)
        t,_=l.handle(s,frame)
        with self.assertRaises(l.Hold):
            l.handle(t,frame)
        with self.assertRaises(l.Hold):
            l.handle(c.initial_model(OTHER),frame)

    def test_no_seed_or_pilot_session(self):
        for label in ("pilot-v2","EXP-F02-SYNTHETIC-TEST",c.SESSION_PREFIX):
            with self.subTest(label=label),self.assertRaises((l.Hold,c.j.Hold)):
                c.initial_model(label)

class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/"fresh"
        self.w=c.SyntheticController.create(self.root,SESSION)
        self.addCleanup(self.w.close)

    def step(self,before="plain",after="marked"):
        self.w.synthetic_prepare(before)
        return self.w.synthetic_confirm(after)

    def assert_held(self,prior):
        self.assertTrue(self.w.held)
        self.assertEqual(self.w.state,prior)
        with self.assertRaises(l.Hold):
            self.w.synthetic_prepare("plain")

    def test_prepare_does_not_update_model(self):
        s=self.w.state
        self.w.synthetic_prepare("plain")
        self.assertIs(self.w.state,s)
        self.assertEqual(c.j.audit(self.root,SESSION).status,"HOLD")

    def test_real_f02_evidence_required_and_replay_matches(self):
        reply=self.step()
        s=self.w.state
        self.assertEqual(s.steps,1)
        prior=files(self.root)
        replay,updates=c.offline_replay(self.root,SESSION,s.head)
        self.assertEqual(replay,s)
        self.assertEqual(updates,(reply,))
        self.assertEqual(files(self.root),prior)

    def test_mixed_fixed_records_replay_deterministic(self):
        # Predetermined test symbols, no fixture call or feedback-driven sequence.
        for before,after in (("plain","marked"),("textured","plain"),("plain","textured"),("marked","plain")):
            self.step(before,after)
        s=self.w.state
        self.w.close()
        a=c.offline_replay(self.root,SESSION,s.head)
        b=c.offline_replay(self.root,SESSION,s.head)
        self.assertEqual(a,b)
        self.assertEqual(a[0],s)
        with self.assertRaises(FileExistsError):
            c.SyntheticController.create(self.root,SESSION)

    def test_forged_receipt_without_commit_cannot_update(self):
        s=self.w.state
        self.w.synthetic_prepare("plain")
        _,forged=c.expected(s,SESSION,"plain","observe","marked")
        with patch.object(self.w._writer,"confirm",return_value=forged):
            with self.assertRaises(l.Hold):
                self.w.synthetic_confirm("marked")
        self.assert_held(s)
        self.assertEqual(c.j.audit(self.root,SESSION).status,"HOLD")

    def test_returned_receipt_wrong_type_or_head(self):
        s=self.w.state
        self.w.synthetic_prepare("plain")
        real=self.w._writer.confirm
        def wrong(i,after):
            return replace(real(i,after),ordinal=True)
        with patch.object(self.w._writer,"confirm",side_effect=wrong):
            with self.assertRaises(l.Hold):
                self.w.synthetic_confirm("marked")
        self.assert_held(s)
        self.assertEqual(len(c.j.audit(self.root,SESSION).records),1)

    def test_db_commit_fault_never_updates(self):
        s=self.w.state
        self.w.synthetic_prepare("plain")
        def stop(label):
            if label=="experience-after-commit":
                raise OSError("synthetic commit interruption")
        with patch.object(c.j,"_checkpoint",side_effect=stop):
            with self.assertRaises(OSError):
                self.w.synthetic_confirm("marked")
        self.assert_held(s)
        self.assertEqual(c.j.audit(self.root,SESSION).status,"HOLD")

    def test_lost_final_return_no_auto_replay(self):
        s=self.w.state
        self.w.synthetic_prepare("plain")
        def stop(label):
            if label=="finalize-after-commit":
                raise KeyboardInterrupt
        with patch.object(c.j,"_checkpoint",side_effect=stop):
            with self.assertRaises(KeyboardInterrupt):
                self.w.synthetic_confirm("marked")
        self.assert_held(s)
        audit=c.j.audit(self.root,SESSION)
        self.assertEqual(audit.status,"VERIFIED-LOCAL-SYNTHETIC")
        reconstructed,_=c.offline_replay(self.root,SESSION,audit.head)
        self.assertEqual(reconstructed.steps,1)
        self.assertEqual(self.w.state.steps,0) # forensic replay not a live update

    def test_tamper_after_commit_cannot_update(self):
        s=self.w.state
        self.w.synthetic_prepare("plain")
        real=self.w._writer.confirm
        def tamper(i,after):
            r=real(i,after)
            p=self.root/c.j.RECEIPTS/"0001.json"
            p.write_bytes(p.read_bytes()+b" ")
            return r
        with patch.object(self.w._writer,"confirm",side_effect=tamper):
            with self.assertRaises(l.Hold):
                self.w.synthetic_confirm("marked")
        self.assert_held(s)

    def test_replay_disagreement_stops_after_durable_commit(self):
        s=self.w.state
        self.w.synthetic_prepare("plain")
        with patch.object(c,"offline_replay",return_value=(s,(b"synthetic wrong response",))):
            with self.assertRaises(l.Hold):
                self.w.synthetic_confirm("marked")
        self.assert_held(s)
        self.assertEqual(len(c.j.audit(self.root,SESSION).records),1)

    def test_invalid_outcome_halts(self):
        s=self.w.state
        self.w.synthetic_prepare("plain")
        with self.assertRaises(c.j.Hold):
            self.w.synthetic_confirm("private")
        self.assert_held(s)

    def test_second_prepare_and_interrupt(self):
        s=self.w.state
        self.w.synthetic_prepare("plain")
        with self.assertRaises(l.Hold):
            self.w.synthetic_prepare("marked")
        self.assert_held(s)
        self.assertEqual(c.j.audit(self.root,SESSION).status,"HOLD")

    def test_missing_pending_rejected(self):
        s=self.w.state
        with self.assertRaises(l.Hold):
            self.w.synthetic_confirm("plain")
        self.assert_held(s)

    def test_replay_requires_anchor_and_no_pending(self):
        with self.assertRaises(l.Hold):
            c.offline_replay(self.root,SESSION,None)
        self.w.synthetic_prepare("plain")
        with self.assertRaises(l.Hold):
            c.offline_replay(self.root,SESSION,self.w.state.head)

    def test_off_policy_journal_cannot_be_replayed(self):
        self.w.close()
        p=self.root.parent/"other"
        with c.j.SyntheticJournal.create(p,OTHER) as w:
            r=w.confirm(w.prepare("switch","plain"),"marked")
        with self.assertRaises(l.Hold):
            c.offline_replay(p,OTHER,r.head)

    def test_joint_rollback_wrong_anchor_denied(self):
        self.step()
        copied=self.root.parent/"copied"
        shutil.copytree(self.root,copied)
        self.step()
        with self.assertRaises(l.Hold):
            c.offline_replay(copied,SESSION,self.w.state.head)

    def test_proposal_response_injection_denied(self):
        s=self.w.state
        with patch.object(l,"handle",return_value=(s,b'{"action":"shell"}')):
            with self.assertRaises(l.Hold):
                self.w.synthetic_prepare("plain")
        self.assert_held(s)

class ReleaseTests(unittest.TestCase):
    def test_direct_cli_and_forged_callback_refused(self):
        callback=Mock()
        for module in (l,c):
            with self.subTest(module=module.__name__),self.assertRaises(l.Hold):
                module.launch(authorized=True,callback=callback)
            p=subprocess.run([sys.executable,"-B",module.__file__,"--pilot"],capture_output=True,timeout=5)
            self.assertEqual(p.returncode,2)
            self.assertIn(b"EXP-G03 NOT AUTHORIZED",p.stderr)
        callback.assert_not_called()

    def test_pinned_f02_source(self):
        self.assertEqual(hashlib.sha256(c._JOURNAL.read_bytes()).hexdigest(),c.F02_SHA256)

    def test_modified_f02_rejected_before_execution(self):
        with tempfile.TemporaryDirectory() as work:
            root=Path(work)
            f03=root/"exp01_g01_f03";f03.mkdir()
            f02=root/"exp01_g01_f02";f02.mkdir()
            for source in ("controller.py","learner.py"):
                shutil.copyfile(Path(__file__).parent/source,f03/source)
            (f02/"journal.py").write_text("raise RuntimeError('UNPINNED-EXECUTED')\n")
            result=subprocess.run([sys.executable,"-B","-c","import controller"],
                                  cwd=f03,capture_output=True,timeout=5)
            self.assertNotEqual(result.returncode,0)
            self.assertIn(b"F02 source hash mismatch",result.stderr)
            self.assertNotIn(b"UNPINNED-EXECUTED",result.stderr)

    def test_pure_learner_has_no_journal_or_external_capabilities_import(self):
        import ast
        tree=ast.parse(Path(l.__file__).read_text())
        imported=set()
        for n in ast.walk(tree):
            if isinstance(n,ast.Import):
                imported.update(a.name for a in n.names)
            elif isinstance(n,ast.ImportFrom):
                imported.add(n.module)
        self.assertEqual(imported,{"dataclasses","fractions","hashlib","json","re","sys"})

if __name__=="__main__":
    unittest.main()
