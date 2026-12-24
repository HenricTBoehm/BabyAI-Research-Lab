"""PRQ-09 synthetic summaries only. No pilot learner is instantiated."""
import copy
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
import unittest

from babyai.eca01.journal import canonical,digest,IntegrityError
from babyai.eca01_custody import state
from babyai.eca01.experiment import CHECKPOINTS
from babyai import eca01_seed_namespace as seeds
from babyai.eca01_analysis import RULES,ARMS,contract,order,order_csv,evaluate


def summary(a,cfg,endpoint,coverage=1.0):
    """Fabricated arithmetic fixture, not an observed model output."""
    f,policy=a["fixture"],a["policy"]
    entropy=0 if f=="E0" else math.log(2)/2
    birth=math.log(20 if f=="E0" else 2)-entropy
    checkpoints={}
    for b in CHECKPOINTS:
        kl=birth if b==0 else endpoint
        checkpoints[str(b)]={"ce":kl+entropy,"entropy":entropy,"excess":kl,
                             "coverage":0 if b==0 else coverage}
    auc=sum((b-a0)*(checkpoints[str(a0)]["excess"]+checkpoints[str(b)]["excess"])/2
            for a0,b in zip(CHECKPOINTS,CHECKPOINTS[1:]))
    reason={"random":"random","least-visited-shared":"least-visited",
            "prediction-error":"surprise","learning-progress":"progress"}[policy]
    s={"manifest":cfg,"count":2000,"head":digest(["synthetic-only",a["run_id"]]),
       "disposition":"target-reached","checkpoints":checkpoints,"final":checkpoints["2000"],
       "mean_prequential_loss":.1,"action_counts":{"0":1000,"1":1000},
       "reason_counts":{reason:2000},"opportunities_per_action":2000,"excess_auc":auc}
    raw=canonical(state(digest(cfg),2000,s["head"])).encode()
    return {"verified_count":2000,"summary":s,"receipt_snapshot":raw.hex(),
            "artifacts":{a["db"]:{"size":1000,"sha256":digest(["fake-db",a["run_id"]])},
                         a["receipt"]:{"size":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}},
            "inventory_error":None}


def recount(plan,report):
    counts=Counter(r["state"] for r in report["runs"])
    report["counts"]={k:counts[k] for k in ("planned","started","completed","failed","incomplete","not-run")}
    terminal=sum(counts[k] for k in ("completed","failed","incomplete","not-run"))
    report["terminally_accounted"]=terminal
    report["all_accounted"]=terminal==160
    report["all_completed"]=counts["completed"]==160
    report["verified_completed_interactions"]=counts["completed"]*2000
    report["unverified_interactions"]=None if counts["failed"] or counts["incomplete"] or counts["started"] else 0
    report["register_events"]=counts["started"]+2*sum(counts[k] for k in ("completed","failed","incomplete"))+counts["not-run"]
    report["register_head"]=digest(["synthetic-register",report["register_events"]])
    report["independent_anchor"]=state(digest(plan),report["register_events"],report["register_head"])


def report_for(plan,values=None):
    rows=[]
    for a in plan["assignments"]:
        arm=next(k for k,v in ARMS.items() if v==a["policy"])
        endpoint=.01 if arm=="D" else .02
        coverage=1.
        if values:
            endpoint,coverage=values(a["fixture"],arm,a["replicate"])
        rows.append({**a,"state":"completed","reason":None,"artifact_root":"synthetic-only",
                     "evidence":summary(a,plan["manifests"][a["run_id"]],endpoint,coverage)})
    report={"study_id":plan["study_id"],"purpose":plan["purpose"],"plan_sha256":digest(plan),
            "store_id":plan["custody"]["store_id"],"runs":rows,
            "planned_runs":160,"interactions_planned":320000}
    recount(plan,report)
    return report


def costs_for(plan,c,report,multiplier=1,reverse=False):
    by={r["run_id"]:r for r in report["runs"]}
    execution=order(plan["assignments"])
    rows=[]
    for o in execution:
        r=by[o["run_id"]]
        if r["state"]!="completed":
            continue
        a=r["evidence"]["artifacts"]
        t=multiplier if o["arm"]=="D" else 1
        rows.append({"run_id":o["run_id"],"run_head":r["evidence"]["summary"]["head"],
                     "sequence":o["sequence"],"write_seconds":t,"replay_seconds":t,
                     "archive_seconds":t,"db_bytes":a[r["db"]]["size"],
                     "receipt_bytes":a[r["receipt"]]["size"],"archive_bytes":800})
    starts=[r["run_id"] for r in execution]
    return {"plan_sha256":digest(plan),"contract_sha256":digest(c),"register_head":report["register_head"],
            "measurement_host_id":"synthetic","runs":rows,"observed_start_order":starts[::-1] if reverse else starts,
            "shared_machine_seconds":10,"shared_retained_bytes":4000,"peak_bytes":1000000}


class PRQ09Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=seeds.make_plan(seeds.PILOT_ID,"a"*32,123)
        cls.c=contract(cls.plan,max_machine_seconds=1000,max_retained_bytes=1000000,max_peak_bytes=2000000)
        cls.full=report_for(cls.plan)
        cls.costs=costs_for(cls.plan,cls.c,cls.full)

    def test_artifacts_match_candidate_design(self):
        root=Path(__file__).resolve().parents[1]/"research"
        self.assertEqual(json.loads((root/"ECA-01-PRQ-09-Decision-Rules-v0.1.0-CANDIDATE.json").read_text()),RULES)
        self.assertEqual((root/"ECA-01-PRQ-09-Execution-Order-v0.1.0-CANDIDATE.csv").read_text(),
                         order_csv(self.plan["assignments"]))
        result=order(self.plan["assignments"])
        self.assertEqual(len(result),160)
        for f in ("E0","E1"):
            for arm in ARMS:
                self.assertEqual(Counter((a["sequence"]-1)%4 for a in result if a["fixture"]==f and a["arm"]==arm),
                                 {0:5,1:5,2:5,3:5})

    def test_full_numeric_pass_never_authorizes(self):
        out=evaluate(self.plan,self.c,self.full,self.costs)
        self.assertEqual(out["scientific_screen"],"PASS")
        self.assertEqual(out["operational_screen"],"PASS")
        self.assertEqual(out["conditional_screen"],"NUMERIC-CONDITIONS-MET-NOT-QUALIFIED")
        self.assertEqual(out["decision"],"HOLD-CANDIDATE-NOT-APPROVED")
        self.assertEqual(len(out["runs"]),160)
        self.assertEqual(out["contrasts"]["E1-D-vs-B"]["excess"]["mean"],.01)
        self.assertEqual(out["contrasts"]["E1-D-vs-B"]["excess"]["positive"],20)

    def test_exact_margin_and_ratio_boundary(self):
        def values(f,a,r):
            return (.01 if a=="D" else .015,1.)
        report=report_for(self.plan,values)
        out=evaluate(self.plan,self.c,report,costs_for(self.plan,self.c,report,multiplier=1.25))
        self.assertEqual(out["scientific_screen"],"PASS")
        self.assertEqual(out["operational_screen"],"PASS")

    def test_both_primary_controls_must_pass(self):
        def values(f,a,r):
            return ({"A":.2,"B":.02,"C":.014,"D":.01}[a],1.)
        out=evaluate(self.plan,self.c,report_for(self.plan,values))
        self.assertEqual(out["scientific_screen"],"FAIL")
        self.assertFalse(next(x["pass"] for x in out["scientific_checks"] if x["rule"]=="E1-D-vs-C-mean-benefit"))

    def test_mean_not_enough_ties_and_repeatability(self):
        def values(f,a,r):
            return (.01 if a=="D" or r>=10 else .05,1.)
        out=evaluate(self.plan,self.c,report_for(self.plan,values))
        e=out["contrasts"]["E1-D-vs-B"]["excess"]
        self.assertEqual(e["positive"],10)
        self.assertEqual(e["ties"],10)
        self.assertEqual(out["scientific_screen"],"FAIL")

    def test_coverage_guard_and_E0_harm_guard(self):
        def coverage(f,a,r):
            return (.01 if a=="D" else .02,.75 if f=="E1" and a=="D" else 1.)
        self.assertEqual(evaluate(self.plan,self.c,report_for(self.plan,coverage))["scientific_screen"],"FAIL")
        def e0(f,a,r):
            return (.03 if f=="E0" and a=="D" else .01 if a=="D" else .02,1.)
        out=evaluate(self.plan,self.c,report_for(self.plan,e0))
        self.assertEqual(out["scientific_screen"],"FAIL")
        self.assertFalse(next(x["pass"] for x in out["scientific_checks"] if x["rule"]=="E0-D-vs-B-E0-no-mean-deterioration-beyond-margin"))

    def test_missing_no_imputation_full_denominator(self):
        r=copy.deepcopy(self.full)
        row=next(x for x in r["runs"] if x["fixture"]=="E1" and x["replicate"]==0 and x["policy"]==ARMS["D"])
        row.update(state="failed",reason="synthetic failure",evidence=None)
        recount(self.plan,r)
        out=evaluate(self.plan,self.c,r)
        self.assertEqual(out["scientific_screen"],"HOLD")
        e=out["contrasts"]["E1-D-vs-B"]
        self.assertEqual(e["excess"]["n"],19)
        self.assertEqual(e["excess"]["expected"],20)
        self.assertIsNone(e["pairs"][0]["excess_difference"])
        self.assertEqual(len(out["runs"]),160)

    def test_missing_entire_row_or_duplicate_is_invalid(self):
        for mutate in (lambda r:r["runs"].pop(),lambda r:r["runs"].__setitem__(1,r["runs"][0])):
            r=copy.deepcopy(self.full)
            mutate(r)
            with self.assertRaises(IntegrityError):
                evaluate(self.plan,self.c,r)

    def test_bad_checkpoint_receipt_seed_anchor_rejected(self):
        for mutate in (
            lambda r:r["runs"][0]["evidence"]["summary"]["checkpoints"].pop("250"),
            lambda r:r["runs"][0]["evidence"]["summary"]["final"].update(excess=float("nan")),
            lambda r:r["runs"][0]["evidence"].update(receipt_snapshot="7b7d"),
            lambda r:r["runs"][0].update(policy_seed=42),
            lambda r:r["independent_anchor"].update(count=0)):
            r=copy.deepcopy(self.full)
            mutate(r)
            with self.assertRaises((IntegrityError,ValueError)):
                evaluate(self.plan,self.c,r)

    def test_cost_and_absolute_caps(self):
        out=evaluate(self.plan,self.c,self.full,costs_for(self.plan,self.c,self.full,multiplier=1.5))
        self.assertEqual(out["operational_screen"],"FAIL")
        tiny=contract(self.plan,max_machine_seconds=1,max_retained_bytes=1,max_peak_bytes=1)
        out=evaluate(self.plan,tiny,self.full,costs_for(self.plan,tiny,self.full))
        self.assertEqual(out["operational_screen"],"FAIL")

    def test_missing_costs_and_null_caps_hold(self):
        self.assertEqual(evaluate(self.plan,self.c,self.full)["operational_screen"],"HOLD")
        no_caps=contract(self.plan)
        out=evaluate(self.plan,no_caps,self.full,costs_for(self.plan,no_caps,self.full))
        self.assertEqual(out["scientific_screen"],"PASS")
        self.assertEqual(out["operational_screen"],"HOLD")
        self.assertEqual(out["conditional_screen"],"HOLD")

    def test_order_and_cost_binding(self):
        out=evaluate(self.plan,self.c,self.full,costs_for(self.plan,self.c,self.full,reverse=True))
        self.assertEqual(out["operational_screen"],"FAIL")
        wrong=copy.deepcopy(self.costs)
        wrong["runs"][0]["run_head"]="0"*64
        with self.assertRaises(IntegrityError):
            evaluate(self.plan,self.c,self.full,wrong)

    def test_contract_mutation_rejected(self):
        c=copy.deepcopy(self.c)
        c["rules"]["benefit_margin_nats"]="0"
        with self.assertRaises(IntegrityError):
            evaluate(self.plan,c,self.full)
        with self.assertRaises(IntegrityError):
            contract(self.plan,max_machine_seconds=2)

    def test_strictly_below_margin_not_rounded_into_pass(self):
        def values(f,a,r):
            return (.01 if a=="D" else .014999999999,1.)
        out=evaluate(self.plan,self.c,report_for(self.plan,values))
        self.assertEqual(out["scientific_screen"],"FAIL")

    def test_coverage_exact_guard_boundary(self):
        def values(f,a,r):
            return (.01 if a=="D" else .02,.75 if f=="E1" and a=="D" and r<4 else 1.)
        out=evaluate(self.plan,self.c,report_for(self.plan,values))
        self.assertEqual(out["scientific_screen"],"PASS")
        self.assertEqual(out["contrasts"]["E1-D-vs-B"]["coverage_loss"]["mean"],.05)

    def test_returned_contract_does_not_mutate_rule_constants(self):
        c=contract(self.plan)
        c["rules"]["benefit_margin_nats"]="0"
        self.assertEqual(RULES["benefit_margin_nats"],"0.005")
        with self.assertRaises(IntegrityError):
            evaluate(self.plan,c,self.full)
