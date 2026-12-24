import unittest
from dataclasses import replace
from model import *

SID = "SYNTHETIC-F07-F02"
SAMPLE = Sample((MAX_AS,), 0)
ADMIT = Admission(SID, *([True] * 8))
FINISH = FinishProof(SID, *([True] * 5))

def ev(kind, t=0, **kwargs):
    return Event(SID, t, kind, sample=kwargs.pop("sample", SAMPLE), **kwargs)

def admitted(n=1):
    return advance(initial(SID, n), ev("admit", proof=ADMIT))

def start(n=1):
    return advance(admitted(n), ev("start-test", 1, ordinal=1))

def check(s, *events):
    for e in events:
        s = advance(s, e)
        invariants(s)
    return s

def committed():
    return check(start(), ev("commit", 2, proof=CommitProof(SID, 1, "r1", True, True, True)))

class Tests(unittest.TestCase):
    def test_normal(self):
        s = check(committed(), ev("update", 3, ordinal=1, record="r1"),
                  ev("finish-test", 4, ordinal=1), ev("finish-work", 5),
                  ev("begin-cleanup", 6), ev("finish-cleanup", 7, proof=FINISH))
        self.assertEqual(s.phase, Phase.COMPLETED)
    def test_persistence_fixture_without_model(self):
        s = check(start(), ev("finish-test", 2, ordinal=1), ev("finish-work", 3),
                  ev("begin-cleanup", 4), ev("finish-cleanup", 5, proof=FINISH))
        self.assertEqual(s.phase, Phase.COMPLETED)
        self.assertEqual(s.updated, ())
    def test_all_eleven(self):
        s = admitted(11)
        for i in range(1, 12):
            s = check(s, ev("start-test", 2*i, ordinal=i), ev("finish-test", 2*i+1, ordinal=i))
        self.assertEqual(check(s, ev("finish-work", 25), ev("begin-cleanup", 26),
                               ev("finish-cleanup", 27, proof=FINISH)).phase, Phase.COMPLETED)
    def test_admission_each_required(self):
        for name in ADMIT.__dataclass_fields__:
            if name != "session":
                with self.subTest(name=name):
                    self.assertEqual(check(initial(SID), ev("admit", proof=replace(ADMIT, **{name:False}))).phase, Phase.HOLD)
    def test_wrong_session(self):
        self.assertEqual(check(initial(SID), replace(ev("admit", proof=ADMIT), session="foreign")).phase, Phase.HOLD)
    def test_strict_boolean(self):
        self.assertEqual(check(initial(SID), ev("admit", proof=replace(ADMIT, integrity=1))).phase, Phase.HOLD)
    def test_bad_plan(self):
        for n in (0,12,True):
            with self.assertRaises(ValueError): initial(SID,n)
    def test_non_synthetic(self):
        with self.assertRaises(ValueError): initial("PILOT")
    def test_bad_time(self):
        self.assertEqual(check(start(), ev("tick", 0)).phase, Phase.STOPPING)
    def test_work_boundary(self):
        self.assertEqual(check(initial(SID), ev("admit", WORK_MS, proof=ADMIT)).phase, Phase.HOLD)
        self.assertEqual(check(admitted(), ev("tick", WORK_MS)).phase, Phase.STOPPING)
    def test_total_boundary(self):
        self.assertEqual(check(start(), ev("tick", TOTAL_MS)).phase, Phase.HOLD)
    def test_test_boundary(self):
        self.assertEqual(check(start(), ev("finish-test", TEST_MS+1, ordinal=1)).phase, Phase.STOPPING)
    def test_test_just_before(self):
        self.assertEqual(check(start(), ev("finish-test", TEST_MS, ordinal=1)).finished, 1)
    def test_resource_boundaries(self):
        self.assertTrue(Sample((MAX_AS,)*4, MAX_EVIDENCE).valid())
        for sample in (None, Sample((MAX_AS,)*5,0), Sample((MAX_AS+1,),0),
                       Sample((1,),MAX_EVIDENCE+1), Sample((True,),0), Sample((),0)):
            self.assertEqual(check(admitted(), ev("tick", sample=sample)).phase, Phase.STOPPING)
    def test_repeated_start(self):
        self.assertEqual(check(start(), ev("start-test", 2, ordinal=1)).phase, Phase.STOPPING)
    def test_wrong_ordinal(self):
        self.assertEqual(check(admitted(), ev("start-test", ordinal=2)).phase, Phase.STOPPING)
    def test_update_without_commit(self):
        self.assertEqual(check(start(), ev("update", 2, ordinal=1, record="a")).updated, ())
    def test_commit_each_required(self):
        for field in ("durable","receipt","head"):
            s = check(start(), ev("commit", 2, proof=replace(CommitProof(SID,1,"r1",True,True,True), **{field:False})))
            self.assertEqual(s.committed, ())
            self.assertEqual(s.phase, Phase.STOPPING)
    def test_duplicate_commit(self):
        self.assertEqual(check(committed(), ev("commit", 3, proof=CommitProof(SID,1,"r1",True,True,True))).phase, Phase.STOPPING)
    def test_wrong_update(self):
        self.assertEqual(check(committed(), ev("update", 3, ordinal=1, record="wrong")).updated, ())
    def test_duplicate_update(self):
        s = check(committed(), ev("update",3,ordinal=1,record="r1"), ev("update",4,ordinal=1,record="r1"))
        self.assertEqual(s.updated, ("r1",))
        self.assertEqual(s.phase, Phase.STOPPING)
    def test_pending_survives_failure(self):
        s = check(committed(), ev("fault", 3), ev("begin-cleanup", 4), ev("finish-cleanup",5,proof=FINISH))
        self.assertEqual(s.phase, Phase.HOLD)
        self.assertEqual(s.pending, "r1")
        self.assertFalse(s.cleanup_verified)
    def test_fault_cleanup_not_success(self):
        s = check(admitted(), ev("fault"), ev("begin-cleanup"), ev("finish-cleanup",proof=FINISH))
        self.assertEqual(s.phase, Phase.HOLD)
        self.assertTrue(s.cleanup_verified)
    def test_cleanup_proof_each_required(self):
        for field in FINISH.__dataclass_fields__:
            if field == "session": continue
            s = check(start(), ev("finish-test",2,ordinal=1), ev("finish-work",3), ev("begin-cleanup",4),
                      ev("finish-cleanup",5,proof=replace(FINISH, **{field:False})))
            self.assertEqual(s.phase,Phase.HOLD)
    def test_cleanup_late(self):
        s = check(start(), ev("finish-test",2,ordinal=1), ev("finish-work",3), ev("begin-cleanup",4),
                  ev("finish-cleanup",TOTAL_MS,proof=FINISH))
        self.assertEqual(s.phase,Phase.HOLD)
        self.assertFalse(s.cleanup_verified)
    def test_no_resume(self):
        s = check(initial(SID), ev("tick"))
        self.assertIs(check(s, ev("admit",proof=ADMIT)),s)
    def test_no_work_during_cleanup(self):
        s = check(start(), ev("fault",2), ev("begin-cleanup",3), ev("update",4,ordinal=1,record="r1"))
        self.assertEqual(s.updated,())
    def test_launch_refusal(self):
        with self.assertRaises(PermissionError): launch(ADMIT)
    def test_cleanup_reserve_not_extended(self):
        s = check(start(), ev("fault",2), ev("begin-cleanup",3), ev("fault",4),
                  ev("finish-cleanup",60002,proof=FINISH))
        self.assertEqual(s.phase,Phase.HOLD)
        self.assertFalse(s.cleanup_verified)
    def test_delayed_observation_no_new_reserve(self):
        self.assertEqual(check(start(), ev("tick", 80001)).phase, Phase.HOLD)
    def test_only_one_commit_per_ordinal_even_if_prior_test_no_commit(self):
        s = check(start(2), ev("finish-test",2,ordinal=1), ev("start-test",3,ordinal=2),
                  ev("commit",4,proof=CommitProof(SID,2,"r2",True,True,True)),
                  ev("update",5,ordinal=2,record="r2"),
                  ev("commit",6,proof=CommitProof(SID,2,"r3",True,True,True)))
        self.assertEqual(s.committed,("r2",))
        self.assertEqual(s.phase,Phase.STOPPING)
    def test_bounded_exploration(self):
        # Finite event alphabet; at most 8 transitions, one synthetic test.
        frontier={initial(SID,1)}
        visited=set(frontier)
        edges=0
        for depth in range(8):
            nxt=set()
            for s in frontier:
                if s.phase in (Phase.HOLD,Phase.COMPLETED): continue
                t=s.now_ms+1
                events=[ev("admit",t,proof=ADMIT),ev("start-test",t,ordinal=1),
                    ev("commit",t,proof=CommitProof(SID,1,"r1",True,True,True)),
                    ev("update",t,ordinal=1,record="r1"),ev("finish-test",t,ordinal=1),
                    ev("finish-work",t),ev("fault",t),ev("begin-cleanup",t),
                    ev("finish-cleanup",t,proof=FINISH),ev("tick",TOTAL_MS),
                    ev("tick",t,sample=Sample((MAX_AS+1,),0))]
                for e in events:
                    ns=advance(s,e); invariants(ns); edges+=1
                    if ns not in visited: nxt.add(ns); visited.add(ns)
            frontier=nxt
        self.assertTrue(any(s.phase is Phase.COMPLETED for s in visited))
        self.assertTrue(any(s.phase is Phase.HOLD for s in visited))
        print(f"bounded exploration: {len(visited)} states, {edges} edges, depth 8, frontier {len(frontier)}")

if __name__ == "__main__":
    unittest.main()
