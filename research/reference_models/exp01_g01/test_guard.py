"""Synthetic DEVELOPMENT ONLY tests. Never call _transition_spec or a learner."""
import unittest
from dataclasses import replace
from fixture import ObservationFrame, validate_fixture
from guard import (ACTIONS, CandidateLimits, Sample, Phase, SymbolicReceipt,
                   initial, prepare, confirm, interrupt, expected_head, launch,
                   ExecutionDenied, MAX_STEPS, MAX_TIME_NS, MAX_RAM_BYTES, MAX_OUTPUT_BYTES)

FRAME=ObservationFrame("plain",ACTIONS)
OK=Sample(1,1,1)

def pending(s=None):
    return prepare(s or initial(),"observe",FRAME,OK)

def fake_receipt(s,after="plain"):
    p=s.pending
    h=expected_head(p,after)
    return SymbolicReceipt(p.ordinal,p.manifest,p.identity,p.prior_head,after,h,h,True,True)

class StructuralTests(unittest.TestCase):
    def test_fixture_static_schema(self):
        self.assertEqual(validate_fixture()["locations"],6)
        self.assertEqual(validate_fixture()["actions"],3)
        self.assertTrue(validate_fixture()["all_locations_structurally_reachable"])
    def test_public_frame_has_only_permitted_fields(self):
        self.assertEqual(set(ObservationFrame.__slots__),{"observation","available_actions"})
    def test_refuse_hidden_or_invalid_observation(self):
        for obs in ("private-location-0","",True,7):
            with self.subTest(obs=obs),self.assertRaises(ValueError):
                ObservationFrame(obs,ACTIONS)
    def test_refuse_mutable_or_altered_action_alphabet(self):
        for actions in (list(ACTIONS),("observe","shell"),("observe",)):
            with self.subTest(actions=actions),self.assertRaises(ValueError):
                ObservationFrame("plain",actions)
    def test_launch_hard_refusal_even_forged_authorization(self):
        touched=[]
        def bomb():
            touched.append(True)
            raise AssertionError("must never execute")
        with self.assertRaises(ExecutionDenied):
            launch(authorized=True,pilot_authorized=True,callback=bomb,seed="FORGED")
        self.assertEqual(touched,[])
    def test_limits_strict_types_and_ceiling(self):
        for kw in (dict(steps=True),dict(steps=0),dict(steps=MAX_STEPS+1),
                   dict(time_ns=MAX_TIME_NS+1),dict(ram_bytes=-1),
                   dict(output_bytes=MAX_OUTPUT_BYTES+1)):
            with self.subTest(kw=kw),self.assertRaises(ValueError):
                CandidateLimits(**kw)

class GuardTests(unittest.TestCase):
    def test_invalid_action_never_creates_pending(self):
        for action in ("shell","network","observe ",True,0,[],None):
            with self.subTest(action=action):
                s=prepare(initial(),action,FRAME,OK)
                self.assertEqual(s.phase,Phase.HOLD)
                self.assertIsNone(s.pending)
                self.assertEqual(s.model_steps,0)
    def test_wrong_scope_stops(self):
        s=prepare(replace(initial(),scope="pilot-v2"),"observe",FRAME,OK)
        self.assertEqual(s.phase,Phase.HOLD)
    def test_wrong_frame_stops(self):
        self.assertEqual(prepare(initial(),"observe",{"observation":"plain"},OK).phase,Phase.HOLD)
    def test_missing_or_unproven_symbolic_boundary(self):
        for sample in (None,Sample(1,1,1,isolation_claim=False),
                       Sample(1,1,1,identity_claim=False),Sample(1,1,1,writable_scope_claim=False),
                       Sample(True,1,1),Sample(-1,1,1)):
            with self.subTest(sample=sample):
                self.assertEqual(prepare(initial(),"observe",FRAME,sample).phase,Phase.HOLD)
    def test_limits_at_boundary_stop(self):
        for sample in (Sample(MAX_TIME_NS,1,1),Sample(1,MAX_RAM_BYTES,1),
                       Sample(1,1,MAX_OUTPUT_BYTES)):
            with self.subTest(sample=sample):
                self.assertEqual(prepare(initial(),"observe",FRAME,sample).phase,Phase.HOLD)
    def test_nonmonotone_sample_stops(self):
        s=prepare(initial(),"observe",FRAME,Sample(10,1,1))
        n=confirm(s,fake_receipt(s),Sample(9,1,1))
        self.assertEqual(n.phase,Phase.HOLD)
        self.assertEqual(n.pending,s.pending)
    def test_pending_intent_is_not_progress(self):
        s=pending()
        self.assertEqual(s.phase,Phase.PENDING)
        self.assertEqual(s.model_steps,0)
        self.assertEqual(s.evidence,())
    def test_second_prepare_while_pending_halts_without_replacing(self):
        s=pending()
        n=prepare(s,"switch",FRAME,OK)
        self.assertEqual(n.phase,Phase.HOLD)
        self.assertEqual(n.pending,s.pending)
    def test_missing_receipt_keeps_pending_and_zero_progress(self):
        s=pending()
        n=confirm(s,None,OK)
        self.assertEqual(n.phase,Phase.HOLD)
        self.assertEqual(n.pending,s.pending)
        self.assertEqual(n.model_steps,0)
    def test_mismatched_receipt_and_identity(self):
        s=pending()
        r=fake_receipt(s)
        for invalid in (replace(r,ordinal=True),replace(r,manifest="wrong"),
                        replace(r,intent_id="wrong"),replace(r,prior_head="wrong"),
                        replace(r,receipt_confirmed=False),replace(r,db_confirmed=False),
                        replace(r,receipt_head="0"*64),replace(r,db_head="0"*64),
                        replace(r,after="hidden")):
            with self.subTest(invalid=invalid):
                n=confirm(s,invalid,OK)
                self.assertEqual(n.phase,Phase.HOLD)
                self.assertEqual(n.pending,s.pending)
                self.assertEqual(n.evidence,())
    def test_limit_reached_between_intent_and_commit_remains_uncertain(self):
        s=pending()
        n=confirm(s,fake_receipt(s),Sample(MAX_TIME_NS,1,1))
        self.assertEqual(n.phase,Phase.HOLD)
        self.assertEqual(n.pending,s.pending)
        self.assertEqual(n.model_steps,0)
    def test_late_receipt_after_interrupt_does_not_resume(self):
        s=pending()
        n=interrupt(s)
        self.assertEqual(confirm(n,fake_receipt(s),OK),n)
        self.assertEqual(n.pending,s.pending)
    def test_synthetic_confirmation_counts_once(self):
        s=pending()
        n=confirm(s,fake_receipt(s),OK)
        self.assertEqual(n.model_steps,1)
        self.assertIsNone(n.pending)
        self.assertEqual(len(n.evidence),1)
        replay=confirm(n,fake_receipt(s),OK)
        self.assertEqual(replay.phase,Phase.HOLD)
        self.assertEqual(replay.model_steps,1)
        self.assertEqual(replay.evidence,n.evidence)
    def test_symbolic_cap_one_no_new_intent(self):
        s=pending(initial(CandidateLimits(steps=1)))
        n=confirm(s,fake_receipt(s),OK)
        self.assertEqual(n.phase,Phase.COMPLETE)
        m=prepare(n,"observe",FRAME,OK)
        self.assertEqual(m.model_steps,1)
        self.assertIsNone(m.pending)
    def test_stop_does_not_erase_prior_confirmed_evidence(self):
        s=pending()
        n=confirm(s,fake_receipt(s),OK)
        stop=prepare(n,"bad",FRAME,OK)
        self.assertEqual(stop.evidence,n.evidence)
        self.assertEqual(stop.head,n.head)
        self.assertEqual(stop.model_steps,1)
    def test_no_actual_seed_or_pilot_manifest_parameter(self):
        with self.assertRaises(TypeError):
            initial(seed="NOT-A-SEED")
        self.assertEqual(len(initial().manifest),64)

if __name__ == "__main__":
    unittest.main()
