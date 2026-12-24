"""PRQ-09 prospective descriptive pilot screen; never authorizes execution.

A supplied report is structurally checked, not independently authenticated.
No learner, environment, journal or witness is opened by this module.
"""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
import sys
from types import SimpleNamespace

from . import eca01_seed_namespace as seeds
from .eca01.experiment import CHECKPOINTS
from .eca01.journal import canonical, digest, IntegrityError
from .eca01_custody import require, state

SCHEMA="eca01-prq09-candidate-v1"
ARMS={"A":"random","B":"least-visited-shared","C":"prediction-error","D":"learning-progress"}
RULES={
    "schema":SCHEMA,"status":"review-candidate-not-approved",
    "primary_fixture":"E1","endpoint":2000,"replicates":20,
    "primary_controls":["B","C"],"benefit_margin_nats":"0.005",
    "min_strictly_positive_pairs":11,"coverage_max_mean_loss":"0.05",
    "coverage_guard_fixtures":["E0","E1"],
    "E0_max_mean_excess_deterioration_nats":"0.005",
    "max_mean_machine_cost_ratio":"1.25","max_mean_retained_cost_ratio":"1.25",
    "cost_guard_fixtures":["E0","E1"],
    "missing_rule":"all-160-completed-and-evidence-consistent; no imputation",
    "uncertainty":"paired descriptive sample SD, range, median, leave-one-out mean range; no inference",
    "order":"replicate blocks; alternate fixtures; rotate arms by replicate and fixture offset",
    "decision":"conditional recommendation to design confirmatory study only; actual HOLD pending independent review"
}


def numeric(value):
    """Exact decimal value of supplied finite JSON number, no rounding at gates."""
    require(type(value) in (int,float) and math.isfinite(value),"Nonfinite or nonnumeric metric")
    return Fraction(str(value))


def ratio(a,b):
    # Zero measured cost is not an interpretable denominator.
    return None if b <= 0 else a/b


def mean(values):
    return sum(values,Fraction(0))/len(values)


def descriptive(values):
    if not values:
        return {"n":0,"expected":20,"mean":None,"median":None,"sample_sd":None,
                "min":None,"max":None,"positive":0,"ties":0,"negative":0,"leave_one_out_mean_range":None}
    m=mean(values)
    leave=[(sum(values)-x)/(len(values)-1) for x in values] if len(values)>1 else []
    return {"n":len(values),"expected":20,"mean":float(m),"median":float(statistics.median(values)),
            "sample_sd":statistics.stdev([float(x) for x in values]) if len(values)>1 else None,
            "min":float(min(values)),"max":float(max(values)),
            "positive":sum(x>0 for x in values),"ties":sum(x==0 for x in values),
            "negative":sum(x<0 for x in values),
            "leave_one_out_mean_range":[float(min(leave)),float(max(leave))] if leave else None}


def order(rows):
    by={(a["replicate"],a["fixture"],a["policy"]):a for a in rows}
    require(len(rows)==len(by)==160,"Order needs 160 unique assignments")
    result=[]
    for r in range(20):
        for f in (("E0","E1") if r%2==0 else ("E1","E0")):
            offset=(r+(2 if f=="E1" else 0))%4
            rotation=list(ARMS)[offset:]+list(ARMS)[:offset]
            for arm in rotation:
                a=by[r,f,ARMS[arm]]
                result.append({"sequence":len(result)+1,"run_id":a["run_id"],
                               "replicate":r,"fixture":f,"arm":arm})
    return result


def order_csv(rows):
    buf=io.StringIO(newline="")
    writer=csv.DictWriter(buf,fieldnames=["sequence","run_id","replicate","fixture","arm"],lineterminator="\n")
    writer.writeheader()
    writer.writerows(order(rows))
    return buf.getvalue()


def validate_pilot_plan(plan):
    require(plan["purpose"]=="pilot-candidate" and plan["seed_design"]["domain"]=="pilot-v2",
            "Only prospective full v2 pilot design")
    client=SimpleNamespace(store_id=plan["custody"]["store_id"],uid=plan["custody"]["custodian_uid"])
    return seeds.validate_plan(plan,client)


def contract(plan,*,max_machine_seconds=None,max_retained_bytes=None,max_peak_bytes=None):
    validate_pilot_plan(plan)
    caps={"max_machine_seconds":max_machine_seconds,"max_retained_bytes":max_retained_bytes,
          "max_peak_bytes":max_peak_bytes}
    require(all(v is None for v in caps.values()) or all(type(v) is int and v>0 for v in caps.values()),
            "Resource limits either all null or all positive integers")
    return {"schema":SCHEMA,"status":"review-candidate-not-approved","study_id":plan["study_id"],
            "plan_sha256":digest(plan),"roster_sha256":digest(plan["assignments"]),
            "rules":json.loads(canonical(RULES)),"rules_sha256":digest(RULES),"order_sha256":digest(order(plan["assignments"])),
            "analysis_source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "resource_limits":caps}


def validate_contract(plan,c):
    require(canonical(c)==canonical(contract(plan,**c["resource_limits"])),
            "Contract or source changed; prospective review required")


def _close(a,b):
    return math.isclose(float(a),float(b),rel_tol=0,abs_tol=1e-12)


def _sha(s):
    return isinstance(s,str) and len(s)==64 and all(x in "0123456789abcdef" for x in s)


def _counts(values,total,allowed):
    require(isinstance(values,dict) and set(values)<=set(allowed)
            and all(type(v) is int and v>0 for v in values.values()) and sum(values.values())==total,
            "Invalid event count inventory")


def validate_summary(a,cfg,e):
    """Validate metadata and numerical consistency, not recreate evidence."""
    require(isinstance(e,dict) and type(e.get("verified_count")) is int and e.get("verified_count")==a["target"]
            and e.get("inventory_error") is None,"Unverified completion")
    s=e["summary"]
    require(canonical(s["manifest"])==canonical(cfg) and type(s["count"]) is int and s["count"]==a["target"]==2000
            and s["disposition"]=="target-reached" and _sha(s["head"]),"Run/config/head mismatch")
    raw=bytes.fromhex(e["receipt_snapshot"])
    require(json.loads(raw)==state(digest(cfg),2000,s["head"]),"Receipt state mismatch")
    artifacts=e["artifacts"]
    require(set(artifacts)=={a["db"],a["receipt"]},"Artifact inventory mismatch")
    require(all(_sha(x["sha256"]) and type(x["size"]) is int and x["size"]>0 for x in artifacts.values()),
            "Invalid artifact inventory")
    require(artifacts[a["receipt"]]=={"sha256":hashlib.sha256(raw).hexdigest(),"size":len(raw)},
            "Receipt digest/size mismatch")
    cp=s["checkpoints"]
    require(set(cp)=={str(b) for b in CHECKPOINTS},"Checkpoint support mismatch")
    entropy=0 if a["fixture"]=="E0" else math.log(2)/2
    alphabet=20 if a["fixture"]=="E0" else 2
    support=40 if a["fixture"]=="E0" else 4
    prev=Fraction(0)
    for b in CHECKPOINTS:
        v=cp[str(b)]
        require(set(v)=={"ce","entropy","excess","coverage"},"Metric fields mismatch")
        ce,h,kl,cov=(numeric(v[k]) for k in ("ce","entropy","excess","coverage"))
        require(ce>=0 and h>=0 and kl>=-Fraction(1,10**12) and _close(h,entropy)
                and _close(ce-h,kl),"Invalid CE/entropy/KL")
        require(prev<=cov<=1 and _close(cov*support,round(cov*support)),"Invalid coverage")
        prev=cov
        if b==0:
            require(cov==0 and _close(ce,math.log(alphabet)),"Invalid birth checkpoint")
    require(canonical(s["final"])==canonical(cp["2000"]),"Final/checkpoint mismatch")
    auc=sum((b-a0)*(numeric(cp[str(a0)]["excess"])+numeric(cp[str(b)]["excess"]))/2
            for a0,b in zip(CHECKPOINTS,CHECKPOINTS[1:]))
    require(math.isclose(float(numeric(s["excess_auc"])),float(auc),rel_tol=1e-12,abs_tol=1e-12),
            "AUC mismatch")
    require(numeric(s["mean_prequential_loss"])>=0,"Invalid trajectory loss")
    require(type(s["opportunities_per_action"]) is int and s["opportunities_per_action"]==2000,"Opportunity denominator missing")
    _counts(s["action_counts"],2000,["0","1","2","3"] if a["fixture"]=="E0" else ["0","1"])
    allowed={"random":["random"],"least-visited-shared":["epsilon","warm-up","least-visited"],
             "prediction-error":["epsilon","warm-up","surprise"],
             "learning-progress":["epsilon","warm-up","progress","fallback"]}
    _counts(s["reason_counts"],2000,allowed[a["policy"]])
    return s


def validate_report(plan,report):
    require(report["plan_sha256"]==digest(plan) and report["study_id"]==plan["study_id"]
            and report["purpose"]==plan["purpose"] and report["store_id"]==plan["custody"]["store_id"],
            "Register identity mismatch")
    require(report["independent_anchor"]==state(digest(plan),report["register_events"],report["register_head"]),
            "Register anchor mismatch")
    lookup={a["run_id"]:a for a in plan["assignments"]}
    supplied=report["runs"]
    require(len(supplied)==160 and len({r["run_id"] for r in supplied})==160
            and set(lookup)=={r["run_id"] for r in supplied},"Incomplete/duplicate/unassigned roster rows")
    observed={}
    counts=Counter()
    for r in supplied:
        a=lookup[r["run_id"]]
        require(all(r[k]==v for k,v in a.items()),"Assignment altered")
        disposition=r["state"]
        require(disposition in ("planned","started","completed","failed","incomplete","not-run"),"Unknown disposition")
        counts[disposition]+=1
        if disposition in ("failed","incomplete","not-run"):
            require(isinstance(r["reason"],str) and r["reason"].strip(),"Missing disposition reason")
        if disposition=="completed":
            s=validate_summary(a,plan["manifests"][r["run_id"]],r["evidence"])
        else:
            require(disposition not in ("planned","started","not-run") or r["evidence"] is None,
                    "Unexpected evidence on unresolved/unstarted row")
            require(r["evidence"] is None or r["evidence"].get("summary") is None,
                    "Unverified row carries result")
            s=None
        observed[r["run_id"]]={"assignment":a,"state":disposition,"reason":r["reason"],"summary":s,
                              "artifacts":None if s is None else r["evidence"]["artifacts"]}
    heads=[o["summary"]["head"] for o in observed.values() if o["summary"] is not None]
    require(len(heads)==len(set(heads)),"Duplicate completed run head")
    states=("planned","started","completed","failed","incomplete","not-run")
    require(report["counts"]=={k:counts[k] for k in states}
            and report["planned_runs"]==160 and report["interactions_planned"]==320000
            and report["verified_completed_interactions"]==counts["completed"]*2000
            and report["all_completed"]==(counts["completed"]==160)
            and report["terminally_accounted"]==sum(counts[k] for k in states[2:])
            and report["all_accounted"]==(sum(counts[k] for k in states[2:])==160)
            and report["register_events"]==counts["started"]+2*sum(counts[k] for k in ("completed","failed","incomplete"))+counts["not-run"]
            and report["unverified_interactions"]==(None if counts["failed"] or counts["incomplete"] or counts["started"] else 0),
            "Register disposition/count mismatch")
    return observed


def costs_by_run(plan,c,report,observed,costs):
    if costs is None:
        return {},None
    require(costs["plan_sha256"]==digest(plan) and costs["contract_sha256"]==digest(c)
            and costs["register_head"]==report["register_head"],"Cost evidence identity mismatch")
    require(isinstance(costs["measurement_host_id"],str) and costs["measurement_host_id"].strip(),
            "Missing host measurement identity")
    expected=order(plan["assignments"])
    seq={r["run_id"]:r["sequence"] for r in expected}
    by={}
    for r in costs["runs"]:
        key=r["run_id"]
        require(key in observed and key not in by,"Duplicate/unassigned cost row")
        o=observed[key]
        require(o["summary"] is not None and r["run_head"]==o["summary"]["head"],"Unverified cost row")
        require(r["sequence"]==seq[key],"Cost schedule identity mismatch")
        a=o["assignment"]
        require(r["db_bytes"]==o["artifacts"][a["db"]]["size"]
                and r["receipt_bytes"]==o["artifacts"][a["receipt"]]["size"],"Cost/artifact size mismatch")
        times=[numeric(r[k]) for k in ("write_seconds","replay_seconds","archive_seconds")]
        sizes=[r[k] for k in ("db_bytes","receipt_bytes","archive_bytes")]
        require(all(x>=0 for x in times) and sum(times)>0
                and all(type(x) is int and x>0 for x in sizes),"Invalid cost measurement")
        by[key]={"machine_seconds":sum(times),"retained_bytes":Fraction(sum(sizes)),
                 **dict(zip(("write_seconds","replay_seconds","archive_seconds"),times)),
                 **dict(zip(("db_bytes","receipt_bytes","archive_bytes"),sizes))}
    starts=costs["observed_start_order"]
    require(isinstance(starts,list) and len(set(starts))==len(starts)
            and all(k in seq for k in starts),"Invalid start order")
    require(numeric(costs["shared_machine_seconds"])>=0 and
            type(costs["shared_retained_bytes"]) is int and costs["shared_retained_bytes"]>=0
            and type(costs["peak_bytes"]) is int and costs["peak_bytes"]>0,"Invalid shared cost measurement")
    order_exact=starts==[r["run_id"] for r in expected]
    return by,{"total_machine_seconds":sum(x["machine_seconds"] for x in by.values())+numeric(costs["shared_machine_seconds"]),
               "total_retained_bytes":sum(x["retained_bytes"] for x in by.values())+costs["shared_retained_bytes"],
               "peak_bytes":costs["peak_bytes"],"order_exact":order_exact}


def evaluate(plan,c,report,costs=None):
    validate_contract(plan,c)
    observed=validate_report(plan,report)
    measured,totals=costs_by_run(plan,c,report,observed,costs)
    index={(o["assignment"]["fixture"],o["assignment"]["replicate"],o["assignment"]["policy"]):o
           for o in observed.values()}
    contrasts={}
    checks=[]
    cost_checks=[]
    complete=all(o["summary"] is not None for o in observed.values())
    def check(target,name,passed):
        target.append({"rule":name,"pass":passed})
    for f in ("E0","E1"):
        for control in ("A","B","C"):
            pairs=[]
            machine,retained=[],[]
            for r in range(20):
                b,d=(index[f,r,ARMS[x]] for x in (control,"D"))
                sb,sd=b["summary"],d["summary"]
                row={"replicate":r,"control_run_id":b["assignment"]["run_id"],
                     "D_run_id":d["assignment"]["run_id"],"control_state":b["state"],"D_state":d["state"],
                     "excess_difference":None,"coverage_loss":None,"auc_difference":None}
                if sb is not None and sd is not None:
                    row["excess_difference"]=numeric(sb["final"]["excess"])-numeric(sd["final"]["excess"])
                    row["coverage_loss"]=numeric(sb["final"]["coverage"])-numeric(sd["final"]["coverage"])
                    row["auc_difference"]=numeric(sb["excess_auc"])-numeric(sd["excess_auc"])
                    kb,kd=row["control_run_id"],row["D_run_id"]
                    if kb in measured and kd in measured:
                        machine.append((measured[kb]["machine_seconds"],measured[kd]["machine_seconds"]))
                        retained.append((measured[kb]["retained_bytes"],measured[kd]["retained_bytes"]))
                pairs.append(row)
            values=[r["excess_difference"] for r in pairs if r["excess_difference"] is not None]
            loss=[r["coverage_loss"] for r in pairs if r["coverage_loss"] is not None]
            aucs=[r["auc_difference"] for r in pairs if r["auc_difference"] is not None]
            key=f+"-D-vs-"+control
            mr=ratio(mean([d for b,d in machine]),mean([b for b,d in machine])) if machine else None
            rr=ratio(mean([d for b,d in retained]),mean([b for b,d in retained])) if retained else None
            contrasts[key]={"pairs":[{k:float(v) if isinstance(v,Fraction) else v for k,v in r.items()} for r in pairs],
                            "excess":descriptive(values),"coverage_loss":descriptive(loss),
                            "auc_difference":descriptive(aucs),"cost_pairs":len(machine),
                            "machine_cost_ratio":None if mr is None else float(mr),
                            "retained_cost_ratio":None if rr is None else float(rr)}
            if control not in ("B","C"):
                continue
            # Partial results remain descriptive. No favorable requirement evaluated
            # using a selected subset or a rounded display value.
            if f=="E1":
                check(checks,key+"-mean-benefit",mean(values)>=Fraction(RULES["benefit_margin_nats"]) if len(values)==20 else None)
                check(checks,key+"-repeatability",sum(x>0 for x in values)>=RULES["min_strictly_positive_pairs"] if len(values)==20 else None)
            else:
                check(checks,key+"-E0-no-mean-deterioration-beyond-margin",mean(values)>=-Fraction(RULES["E0_max_mean_excess_deterioration_nats"]) if len(values)==20 else None)
            check(checks,key+"-coverage-guard",mean(loss)<=Fraction(RULES["coverage_max_mean_loss"]) if len(loss)==20 else None)
            check(cost_checks,key+"-machine-ratio",mr<=Fraction(RULES["max_mean_machine_cost_ratio"]) if len(machine)==20 and mr is not None else None)
            check(cost_checks,key+"-retained-ratio",rr<=Fraction(RULES["max_mean_retained_cost_ratio"]) if len(retained)==20 and rr is not None else None)
    all_costs=complete and len(measured)==160 and totals is not None
    caps=c["resource_limits"]
    if all_costs:
        require(totals["peak_bytes"]>=totals["total_retained_bytes"],"Peak storage below retained inventory")
        check(cost_checks,"full-prespecified-start-order",totals["order_exact"])
        for limit,value in (("max_machine_seconds","total_machine_seconds"),("max_retained_bytes","total_retained_bytes"),("max_peak_bytes","peak_bytes")):
            check(cost_checks,limit,totals[value]<=caps[limit] if caps[limit] is not None else None)
    else:
        check(cost_checks,"complete-cost-inventory",None)
    def screen(ready,items):
        if not ready:
            return "HOLD"
        if any(x["pass"] is False for x in items):
            return "FAIL"
        return "PASS" if all(x["pass"] is True for x in items) else "HOLD"
    science=screen(complete,checks)
    operation=screen(all_costs,cost_checks)
    rows=[]
    for a in plan["assignments"]:
        o=observed[a["run_id"]]
        s=o["summary"]
        rows.append({"assignment":a,"state":o["state"],"reason":o["reason"],
                     "checkpoints":None if s is None else s["checkpoints"],
                     "excess_auc":None if s is None else s["excess_auc"],
                     "mean_prequential_loss":None if s is None else s["mean_prequential_loss"],
                     "action_counts":None if s is None else s["action_counts"],
                     "reason_counts":None if s is None else s["reason_counts"],
                     "opportunities_per_action":None if s is None else s["opportunities_per_action"],
                     "E1_stochastic_allocation":(s["action_counts"].get("1",0)/s["opportunities_per_action"]
                                                   if s is not None and a["fixture"]=="E1" else None),
                     "operational":None if a["run_id"] not in measured else
                       {k:float(v) for k,v in measured[a["run_id"]].items()}})
    return {"schema":SCHEMA,"plan_sha256":digest(plan),"contract_sha256":digest(c),
            "register_head":report["register_head"],"counts":report["counts"],
            "scientific_screen":science,"operational_screen":operation,
            "scientific_checks":checks,"operational_checks":cost_checks,
            "conditional_screen":("NUMERIC-CONDITIONS-MET-NOT-QUALIFIED" if science==operation=="PASS" else "HOLD"),
            "decision":"HOLD-CANDIDATE-NOT-APPROVED",
            "custody_and_approval":"UNVERIFIED by offline analysis; independent review required",
            "operational_totals":None if totals is None else
                 {k:float(v) if isinstance(v,Fraction) else v for k,v in totals.items()},
            "contrasts":contrasts,"runs":rows}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("rules")
    sub.add_parser("order")
    p=sub.add_parser("contract")
    p.add_argument("--plan",type=Path,required=True)
    for key in ("max-machine-seconds","max-retained-bytes","max-peak-bytes"):
        p.add_argument("--"+key,type=int)
    p=sub.add_parser("evaluate")
    for key in ("plan","contract","report"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--costs",type=Path)
    args=parser.parse_args()
    if args.command=="rules":
        print(json.dumps(RULES,indent=2))
    elif args.command=="order":
        sys.stdout.write(order_csv(seeds.roster(seeds.PILOT_ID)))
    elif args.command=="contract":
        print(json.dumps(contract(json.loads(args.plan.read_text()),max_machine_seconds=args.max_machine_seconds,
                                  max_retained_bytes=args.max_retained_bytes,max_peak_bytes=args.max_peak_bytes),indent=2))
    else:
        print(json.dumps(evaluate(json.loads(args.plan.read_text()),json.loads(args.contract.read_text()),
                                  json.loads(args.report.read_text()),
                                  None if args.costs is None else json.loads(args.costs.read_text())),
                         indent=2,allow_nan=False))


if __name__=="__main__":
    main()
