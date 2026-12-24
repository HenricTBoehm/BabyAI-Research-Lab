"""Custodied ECA-01 development adapter; historic modules/manifests unchanged.

Only technical execution is enabled until the remaining PRQ gates are closed.
"""
import argparse
from collections import Counter
from contextlib import closing
import fcntl
import hashlib
import json
from math import fsum, log
from pathlib import Path
import sqlite3
import tempfile

from . import eca01_registry as legacy
from .eca01.experiment import manifest, CHECKPOINTS, LIMIT
from .eca01.evaluator import evaluate
from .eca01.fixtures import fixture
from .eca01.learner import Learner
from .eca01.journal import Journal, IntegrityError, canonical, digest
from .eca01_custody import AnchoredJournal, WitnessClient, StdioWitnessClient, require, state

SCHEMA = "eca01-hardened-v1"


def source_hashes():
    root = Path(__file__).parent
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
            (root/"eca01_custody.py",root/"eca01_hardened.py")}


def make_plan(study_id, store_id, custodian_uid, *, technical=False):
    plan = legacy.make_plan(study_id,technical=technical)
    plan["custody"] = {"schema":SCHEMA,"store_id":store_id,"custodian_uid":custodian_uid,
                       "sources":source_hashes(),"stream":"register:"+study_id}
    for a in plan["assignments"]:
        if technical:
            # New custody tests must not use the historical pilot namespace.
            for stream in ("environment","policy"):
                a[stream+"_seed"] = int(digest([SCHEMA,"technical",stream,a["fixture"],a["replicate"]])[:16],16)
        cfg = manifest(a["fixture"],a["policy"],a["environment_seed"],a["policy_seed"])
        cfg["custody"] = {"schema":SCHEMA,"store_id":store_id,"custodian_uid":custodian_uid,
                          "sources":source_hashes(),"stream":"run:"+a["run_id"]}
        plan["manifests"][a["run_id"]] = cfg
    return legacy.normalized(plan)


def validate_plan(plan,client):
    binding = plan["custody"]
    require(binding["store_id"] == client.store_id and binding["custodian_uid"] == client.uid,
            "Pinned custodian mismatch")
    expected = make_plan(plan["study_id"],client.store_id,client.uid,
                         technical=plan["purpose"]=="technical-test")
    require(canonical(expected)==canonical(plan),"Hardened plan or source identity mismatch")
    return expected


def _execute(journal, cfg, target, *, replay_only=False):
    """Same online update/policy/evaluator as historical ECA-01.

    Separate orchestration keeps historical source manifests unchanged.
    """
    require(type(target) is int and journal.count <= target <= LIMIT,"Invalid target or truncation")
    if replay_only:
        require(journal.count == target,"Replay cannot extend history")
    env = fixture(cfg["fixture"],cfg["environment_seed"])
    learner = Learner(env.observations,env.actions,cfg["policy_seed"],cfg["policy"],cfg["m"],cfg["epsilon"])
    checkpoints = {0:evaluate(cfg["fixture"],learner)}

    def propose():
        o = env.observe()
        a,reason = learner.choose(o)
        scores = [{"action":b,"visits":learner.count(o,b),"scores":learner.scores(o,b)}
                  for b in learner.actions]
        probabilities = learner.distribution(o,a)
        outcome = env.step(a)
        probability = probabilities[outcome]
        return {"observation":o,"action":a,"outcome":outcome,"reason":reason,
                "scores":scores,"probability":probability,"loss":-log(probability)}

    def learn(event,step):
        learner.commit(tuple(event["observation"]),event["action"],tuple(event["outcome"]),
                       event["probability"],event["loss"])
        if step in CHECKPOINTS:
            checkpoints[step] = evaluate(cfg["fixture"],learner)

    for step,saved in enumerate(journal.events,1):
        require(canonical(propose())==canonical(saved),f"Replay diverged at {step}")
        learn(saved,step)
    while journal.count < target:
        event = propose()
        journal.append(event)  # acknowledgement includes independent anchor
        learn(event,journal.count)
    if isinstance(journal,AnchoredJournal):
        journal.check()
    losses = [event["loss"] for event in journal.events]
    return {"manifest":cfg,"count":journal.count,"head":journal.head,"disposition":"target-reached",
            "checkpoints":checkpoints,"final":evaluate(cfg["fixture"],learner),
            "mean_prequential_loss":fsum(losses)/len(losses) if losses else None,
            "action_counts":dict(Counter(e["action"] for e in journal.events)),
            "reason_counts":dict(Counter(e["reason"] for e in journal.events)),
            "opportunities_per_action":journal.count,
            "excess_auc":sum((b-a)*(checkpoints[a]["excess"]+checkpoints[b]["excess"])/2
                             for a,b in zip(CHECKPOINTS,CHECKPOINTS[1:])) if target==LIMIT else None}


def completed_evidence(root,a,cfg,client):
    """Verify on read-only SQLite backup; no original artifact writes."""
    db,receipt,lock = legacy._artifact_paths(root,a)
    guard_path = Path(str(db)+".custody-lock")
    stream = cfg["custody"]["stream"]
    with guard_path.open("a") as guard,lock.open("a") as local_lock:
        fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
        fcntl.flock(local_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        require(not Path(str(db)+".custody-pending").exists(),"Unresolved run transaction")
        require(db.is_file() and receipt.is_file(),"Completed artifacts missing")
        before = {p.name:{"sha256":legacy._sha(p),"size":p.stat().st_size} for p in (db,receipt)}
        raw = receipt.read_bytes()
        expected = json.loads(raw)
        require(expected == state(digest(cfg),a["target"],expected["head"]),"Receipt/config or budget mismatch")
        require(client.head(stream)==expected,"Independent run anchor mismatch")
        with tempfile.TemporaryDirectory() as temp:
            copy_db,copy_receipt = Path(temp)/"copy.db",Path(temp)/"copy.json"
            with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True)) as src:
                with closing(sqlite3.connect(copy_db)) as dest:
                    src.backup(dest)
            copy_receipt.write_bytes(raw)
            with Journal(copy_db,copy_receipt,cfg) as copy:
                summary = _execute(copy,cfg,a["target"],replay_only=True)
            require(summary["head"]==expected["head"],"Replay head mismatch")
        require(client.head(stream)==expected,"Independent run anchor changed")
        require(before == {p.name:{"sha256":legacy._sha(p),"size":p.stat().st_size} for p in (db,receipt)},
                "Original artifacts changed")
        return {"artifacts":before,"verified_count":a["target"],"receipt_snapshot":raw.hex(),
                "summary":legacy.normalized(summary),"inventory_error":None}


class HardenedRegister(legacy.StudyRegister):
    """Use the original terminal-state reducer with custodied persistence."""
    def __init__(self,db,receipt,plan,client,*,create=False):
        self.plan = validate_plan(plan,client)
        self.client = client
        self.roster = {a["run_id"]:a for a in self.plan["assignments"]}
        self.entries = {key:{"state":"planned","reason":None,"evidence":None,"artifact_root":None}
                        for key in self.roster}
        self.journal = AnchoredJournal(db,receipt,self.plan,client,self.plan["custody"]["stream"],create=create)
        try:
            for event in self.journal.events:
                self._apply(event)
        except BaseException:
            self.journal.close()
            raise

    def start(self,key,root):
        self.journal.check()
        require(self.plan["purpose"]=="technical-test","Pilot gate HOLD: technical plans only")
        require(key in self.roster,"Unassigned run")
        require(self.client.head(self.plan["manifests"][key]["custody"]["stream"]) is None,
                "Run anchor already enrolled before start")
        super().start(key,root)

    def run_assignment(self,key,target,*,create=False):
        self.journal.check()
        require(self.plan["purpose"]=="technical-test","Pilot gate HOLD: technical plans only")
        require(key in self.roster and self.entries[key]["state"]=="started","Assignment not started")
        a,cfg = self.roster[key],self.plan["manifests"][key]
        require(type(target) is int and 0 <= target <= a["target"],"Target outside assignment")
        db,receipt,_ = legacy._artifact_paths(self.entries[key]["artifact_root"],a)
        with AnchoredJournal(db,receipt,cfg,self.client,cfg["custody"]["stream"],create=create) as journal:
            result = _execute(journal,cfg,target)
        self.journal.check()
        return result

    def finish(self,key,state,root=None,reason=None):
        self.journal.check()
        if state != "completed":
            return super().finish(key,state,root,reason)
        require(self.plan["purpose"]=="technical-test","Pilot gate HOLD")
        require(key in self.roster and self.entries[key]["state"]=="started","Assignment not started")
        require(root is not None and str(Path(root).resolve())==self.entries[key]["artifact_root"],
                "Artifact root mismatch")
        evidence = completed_evidence(root,self.roster[key],self.plan["manifests"][key],self.client)
        self._record(key,state,reason,evidence,str(Path(root).resolve()))

    def report(self):
        anchor = self.journal.check()
        result = super().report()
        result["independent_anchor"] = anchor
        result["store_id"] = self.client.store_id
        return result


def diagnose(db,receipt,client,stream):
    """Read-only triage. No offsets advanced, no synthesized receipts."""
    db,receipt = Path(db),Path(receipt)
    report = {"stream":stream,"store_id":client.store_id,
              "pending":Path(str(db)+".custody-pending").exists(),
              "db_present":db.is_file(),"receipt_present":receipt.is_file(),
              "witness":None,"local_receipt":None,"db_meta":None,"pending_record":None,"artifact_digests":{},"errors":[]}
    pending=Path(str(db)+".custody-pending")
    for p in (db,receipt,pending):
        if p.is_file():
            try:
                report["artifact_digests"][str(p)] = legacy._sha(p)
                if p == pending:
                    report["pending_record"] = json.loads(p.read_text())
            except Exception as exc:
                report["errors"].append("inventory: "+type(exc).__name__+": "+str(exc))
    try:
        report["witness"] = client.head(stream)
    except Exception as exc:
        report["errors"].append("witness: "+type(exc).__name__+": "+str(exc))
    try:
        report["local_receipt"] = json.loads(receipt.read_text())
    except Exception as exc:
        report["errors"].append("receipt: "+type(exc).__name__+": "+str(exc))
    try:
        with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True)) as conn:
            rows = conn.execute("SELECT manifest,count,head FROM meta").fetchall()
            require(len(rows)==1,"Invalid DB metadata")
            cfg,n,h = rows[0]
            report["db_meta"] = state(digest(json.loads(cfg)),n,h)
    except Exception as exc:
        report["errors"].append("db: "+type(exc).__name__+": "+str(exc))
    report["heads_match"] = (report["witness"] is not None and report["witness"]==report["local_receipt"]==report["db_meta"])
    report["disposition"] = "heads-match-not-replay-qualified" if report["heads_match"] and not report["pending"] and not report["errors"] else "HOLD-reconciliation-required"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    transport=parser.add_mutually_exclusive_group(required=True)
    transport.add_argument("--socket")
    transport.add_argument("--broker",help="Fixed custodian-configured executable (stdio transport)")
    parser.add_argument("--store-id",required=True)
    parser.add_argument("--custodian-uid",type=int,required=True)
    sub = parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("plan")
    p.add_argument("--study-id",required=True)
    p.add_argument("--technical",action="store_true")
    for command in ("init","status","start","run","finish","diagnose"):
        p=sub.add_parser(command)
        p.add_argument("--db",type=Path,required=True)
        p.add_argument("--receipt",type=Path,required=True)
        if command=="diagnose":
            p.add_argument("--stream",required=True)
            continue
        p.add_argument("--plan",type=Path,required=True)
        if command in ("start","run","finish"):
            p.add_argument("--run-id",required=True)
        if command in ("start","finish"):
            p.add_argument("--artifacts",type=Path,required=command=="start")
        if command=="run":
            p.add_argument("--target",type=int,required=True)
            p.add_argument("--create",action="store_true")
        if command=="finish":
            p.add_argument("--state",choices=legacy.TERMINAL,required=True)
            p.add_argument("--reason")
    args=parser.parse_args()
    client=(WitnessClient(args.socket,args.store_id,args.custodian_uid) if args.socket else
            StdioWitnessClient([args.broker],args.store_id,args.custodian_uid))
    if args.command=="plan":
        print(json.dumps(make_plan(args.study_id,client.store_id,client.uid,technical=args.technical),indent=2))
        return
    if args.command=="diagnose":
        print(json.dumps(diagnose(args.db,args.receipt,client,args.stream),indent=2))
        return
    plan=json.loads(args.plan.read_text())
    with HardenedRegister(args.db,args.receipt,plan,client,create=args.command=="init") as register:
        if args.command=="start":
            register.start(args.run_id,args.artifacts)
        elif args.command=="run":
            result=register.run_assignment(args.run_id,args.target,create=args.create)
            print(json.dumps(result,indent=2))
            return
        elif args.command=="finish":
            register.finish(args.run_id,args.state,args.artifacts,args.reason)
        print(json.dumps(register.report(),indent=2))


if __name__=="__main__":
    main()
