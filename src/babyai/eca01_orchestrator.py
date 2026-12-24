"""REL01 development-only orchestrator; production release is hard-disabled.

No trust in caller-supplied approval strings, mock signatures or gate flags.
The rehearsal exercises control flow, not independent operational authority.
"""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import shutil
import sqlite3
import tempfile
import time

from . import eca01_analysis as analysis, eca01_hardened as hardened
from . import eca01_resources as resources, eca01_seed_namespace as seeds
from .eca01.journal import canonical, digest
from .eca01_custody import AnchoredJournal, StdioWitnessClient, fsync_dir, require, state

SCHEMA = "eca01-rel01-rehearsal-v1"
LIMIT_KEYS = ("max_machine_seconds", "max_retained_bytes", "max_peak_bytes", "min_free_bytes")


def pilot_status(*, release=None):
    """Pure unconditional refusal. No plan, release file or witness is opened."""
    return {"decision":"HOLD-NOT-AUTHORIZED", "pilot_authorized":False,
            "execution_enabled":False, "release_present":release is not None,
            "reason":"Independent operational/scientific qualification and authenticated release adapter absent"}


def refuse_pilot(*, release=None):
    require(False, pilot_status(release=release)["reason"])


def sources():
    base=Path(__file__).resolve().parent
    paths=[base/name for name in ("eca01_orchestrator.py","eca01_seed_namespace.py",
           "eca01_registry.py","eca01_hardened.py","eca01_custody.py",
           "eca01_resources.py","eca01_analysis.py")]
    paths+=sorted((base/"eca01").glob("*.py"))
    return {str(p.relative_to(base)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def development_order(plan):
    """Same fixture/arm rotation as the first pilot block, but dev IDs only."""
    a=plan["assignments"]
    require(len(a)==8 and all(x["replicate"]==0 and x["target"]==8 and
            x["seed_namespace"]=="development-v2" for x in a),"Only bounded mini development assignments")
    lookup={(x["fixture"],x["policy"]):x["run_id"] for x in a}
    require(len(lookup)==8,"Duplicate development assignment")
    arms=list(analysis.ARMS.values())
    return [lookup[f,p] for f,order in (("E0",arms),("E1",arms[2:]+arms[:2])) for p in order]


def rehearsal_binding(plan,client,host_id,limits):
    """Bind exact technical plan and caps, never an owner release."""
    require(isinstance(plan,dict) and plan.get("purpose")=="technical-test",
            "HOLD: rehearsal accepts only technical-test plans")
    require(plan["study_id"].startswith("REL01-"),"Dedicated REL01 development identity required")
    require(plan["approval_reference"] is None,"Approval strings are not rehearsal authority")
    seeds.validate_plan(plan,client)
    require(isinstance(host_id,str) and host_id.strip(),"Host label required")
    require(isinstance(limits,dict) and set(limits)==set(LIMIT_KEYS)
            and all(type(v) is int and v>0 for v in limits.values()),"Positive integer development limits required")
    require(limits["max_peak_bytes"]>=limits["max_retained_bytes"],"Peak below retained limit")
    return {"schema":SCHEMA,"disposition":"development-only-not-authorized",
            "pilot_authorized":False,"plan_sha256":digest(plan),"assignment_order":development_order(plan),
            "measurement_host_id":host_id,"store_id":client.store_id,"custodian_uid":client.uid,
            "python":platform.python_version(),"platform":platform.platform(),"sqlite":sqlite3.sqlite_version,
            "source_sha256":sources(),"development_limits":dict(limits)}


def verify_binding(plan,binding,client):
    require(isinstance(binding,dict) and binding.get("pilot_authorized") is False,
            "Pilot authorization is not accepted")
    expected=rehearsal_binding(plan,client,binding["measurement_host_id"],binding["development_limits"])
    require(canonical(binding)==canonical(expected),"Rehearsal binding mismatch")
    return expected


def archive_proof(root, assignment, evidence, binding_sha, sequence):
    """Copy verified originals and persist an exact development archive manifest."""
    dest=root/"archive"/assignment["run_id"]
    size=resources.archive_verified(root/"originals",dest,assignment,evidence)
    proof={"schema":SCHEMA,"scope":"local-development-copy-only","binding_sha256":binding_sha,
           "sequence":sequence,"run_id":assignment["run_id"],"run_head":evidence["summary"]["head"],
           "verified_count":evidence["verified_count"],"artifacts":evidence["artifacts"],
           "receipt_snapshot":evidence["receipt_snapshot"],"archive_bytes":size}
    resources.exclusive_json(dest/"verification.json",proof)
    return proof


def check_archive(root, proof):
    dest=root/"archive"/proof["run_id"]
    require(json.loads((dest/"verification.json").read_text())==proof,"Archive manifest changed")
    for name,expected in proof["artifacts"].items():
        path=dest/name
        require(path.is_file() and not path.is_symlink() and path.stat().st_nlink==1
                and path.stat().st_size==expected["size"] and
                hashlib.sha256(path.read_bytes()).hexdigest()==expected["sha256"],
                "Archive bytes changed")


def rehearse(root, plan, binding, client):
    """Execute exactly eight technical assignments, one attempt, no resume.

    Witness acknowledgement anchors local archive evidence; it does not prove
    transfer to an independent archive. All caps are local boundary checks.
    """
    verify_binding(plan,binding,client)   # before any path or witness access
    # Deep copy after validation so mutation of caller objects cannot alter execution.
    plan=json.loads(canonical(plan))
    binding=json.loads(canonical(binding))
    binding_sha=digest(binding)
    limits=binding["development_limits"]
    order=binding["assignment_order"]
    study=plan["study_id"]
    control_stream="rel01-control:"+study
    register_stream=plan["custody"]["stream"]
    archive_streams={key:"rel01-archive:"+key for key in order}
    # Reject any previously enrolled stream before creating evidence or starting.
    streams=[control_stream,register_stream]+[plan["manifests"][k]["custody"]["stream"] for k in order]+list(archive_streams.values())
    require(len(set(streams))==len(streams),"Stream alias")
    root=Path(root).absolute()
    require(not root.exists() and not root.is_symlink() and root.parent.resolve()==root.parent,
            "Fresh, non-aliased rehearsal root required")
    require(all(client.head(s) is None for s in streams),"Previously enrolled rehearsal stream")
    require(shutil.disk_usage(root.parent).free>=limits["min_free_bytes"],"Free-space floor breached")
    root.mkdir(mode=0o700)
    fsync_dir(root.parent)
    for name in ("originals","archive","scratch"):
        (root/name).mkdir()
    fsync_dir(root)
    meter=resources.Meter(root,limits["min_free_bytes"])
    resources.exclusive_json(root/"plan.json",plan)
    resources.exclusive_json(root/"rehearsal-binding.json",binding)
    archive_records=[]
    prior=tempfile.tempdir
    tempfile.tempdir=str(root/"scratch")  # dedicated single-threaded CLI
    try:
        def budget():
            verify_binding(plan,binding,client)
            require(json.loads((root/"rehearsal-binding.json").read_text())==binding
                    and json.loads((root/"plan.json").read_text())==plan,"Bound inputs changed")
            retained=resources.inventory(root)
            meter.peak=max(meter.peak,retained)
            require((time.perf_counter_ns()-meter.origin)/1e9 <= limits["max_machine_seconds"],
                    "Development elapsed cap exceeded")
            require(retained<=limits["max_retained_bytes"] and meter.peak<=limits["max_peak_bytes"],
                    "Development local byte cap exceeded")
            require(shutil.disk_usage(root).free>=limits["min_free_bytes"],"Free-space floor breached")
        budget()
        with AnchoredJournal(root/"control.sqlite",root/"control.json",binding,client,control_stream,create=True) as control, \
                seeds.SeedSeparatedRegister(root/"register.sqlite",root/"register.json",plan,client,create=True) as reg:
            def guard(*, deep=False):
                budget()
                control.check()
                reg.journal.check()
                # Previous archives/anchors checked before each next start and at closure.
                # Latest ACK also checked at every subsequent phase boundary.
                for proof,ack in (archive_records if deep else archive_records[-1:]):
                    check_archive(root,proof)
                    require(client.head(archive_streams[proof["run_id"]])==ack,"Archive ACK missing or changed")
                    cfg=plan["manifests"][proof["run_id"]]
                    require(client.head(cfg["custody"]["stream"])==
                            state(digest(cfg),proof["verified_count"],proof["run_head"]),
                            "Previous run anchor changed")
            def record(event,**fields):
                guard()
                control.append({"event":event,**fields})
                guard()
            record("rehearsal-open",binding_sha256=binding_sha)
            for sequence,key in enumerate(order,1):
                a=reg.roster[key]
                cfg=plan["manifests"][key]
                guard(deep=True)
                require(all(reg.entries[k]["state"]==("completed" if i<sequence-1 else "planned")
                            for i,k in enumerate(order)),"Unexpected register sequence")
                require(client.head(cfg["custody"]["stream"]) is None
                        and client.head(archive_streams[key]) is None,"Run or archive stream already enrolled")
                meter.begin(key)
                record("start-intent",sequence=sequence,run_id=key,register_head=reg.journal.head)
                def phase(name,fn):
                    record("phase-intent",sequence=sequence,run_id=key,phase=name)
                    result,seconds=meter.phase(key,name,fn)
                    record("phase-completed",sequence=sequence,run_id=key,phase=name,seconds=seconds)
                    return result,seconds
                phase("start",lambda:reg.start(key,root/"originals"))
                meter.event(event="started",run_id=key)
                meter.started.append(key)
                record("started",sequence=sequence,run_id=key,register_head=reg.journal.head)
                _,w=phase("write",lambda:reg.run_assignment(key,a["target"],create=True))
                evidence,r=phase("replay",lambda:hardened.completed_evidence(root/"originals",a,cfg,client))
                def retain():
                    proof=archive_proof(root,a,evidence,binding_sha,sequence)
                    check_archive(root,proof)
                    budget()
                    ack=state(digest(proof),0,digest(proof))
                    client.enroll(archive_streams[key],ack)
                    require(client.head(archive_streams[key])==ack,"Archive ACK not confirmed")
                    archive_records.append((proof,ack))
                    return proof
                proof,ar=phase("archive",retain)
                record("archive-acknowledged",sequence=sequence,run_id=key,
                       proof_sha256=digest(proof),run_head=proof["run_head"])
                # Existing completion performs its own exact read-only replay.
                phase("terminal",lambda:reg.finish(key,"completed",root/"originals"))
                require(canonical(reg.entries[key]["evidence"])==canonical(evidence),
                        "Terminal evidence differs from archived replay")
                row={"run_id":key,"run_head":proof["run_head"],"sequence":sequence,
                     "write_seconds":w,"replay_seconds":r,"archive_seconds":ar,
                     "db_bytes":evidence["artifacts"][a["db"]]["size"],
                     "receipt_bytes":evidence["artifacts"][a["receipt"]]["size"],
                     "archive_bytes":proof["archive_bytes"]}
                meter.finish(row)
                record("terminal-verified",sequence=sequence,run_id=key,
                       register_head=reg.journal.head,cost_row_sha256=digest(row))
            report=reg.report()
            require(report["all_completed"] and report["verified_completed_interactions"]==64,
                    "Incomplete rehearsal")
            resources.exclusive_json(root/"register-report.json",report)
            record("rehearsal-verified",register_head=report["register_head"],report_sha256=digest(report))
            final={"schema":SCHEMA,"disposition":"development-rehearsal-only",
                   "pilot_authorized":False,"operationally_qualified":False,
                   "binding_sha256":binding_sha,"precompletion_control_head":control.head,
                   "report_requires_latest_completion_anchor":True,"register_head":report["register_head"],
                   "verified_development_interactions":64,"archive_acknowledgements":len(archive_records),
                   **meter.result()}
            resources.exclusive_json(root/"rehearsal-report.json",final)
            guard(deep=True)
            # Final success marker anchored AFTER report and final guard.
            control.append({"event":"rehearsal-complete","report_sha256":digest(final)})
            guard(deep=True)
            return {**final,"completion_control_head":control.head}
    except BaseException as exc:
        # Never try to repair or append to a potentially poisoned witness.
        # Missing stop record after logging failure itself remains uncertainty.
        try:
            meter.event(event="rehearsal-stopped",error=type(exc).__name__)
        except BaseException:
            pass
        raise
    finally:
        tempfile.tempdir=prior


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("pilot-status",help="Read-only unconditional HOLD")
    sub.add_parser("pilot",help="Always refused; never accesses artifacts")
    p=sub.add_parser("rehearse")
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--study-id",required=True)
    p.add_argument("--host-id",required=True)
    p.add_argument("--broker",required=True,help="Authorized disposable development broker only")
    p.add_argument("--store-id",required=True)
    p.add_argument("--custodian-uid",required=True,type=int)
    for k in LIMIT_KEYS:
        p.add_argument("--"+k.replace("_","-"),type=int,required=True)
    args=parser.parse_args()
    if args.command=="pilot-status":
        print(canonical(pilot_status()))
        return
    if args.command=="pilot":
        parser.exit(2,canonical(pilot_status())+"\n")
    client=StdioWitnessClient([args.broker],args.store_id,args.custodian_uid)
    plan=seeds.make_plan(args.study_id,client.store_id,client.uid,technical=True)
    binding=rehearsal_binding(plan,client,args.host_id,{k:getattr(args,k) for k in LIMIT_KEYS})
    print(canonical(rehearse(args.root,plan,binding,client)))


if __name__=="__main__":
    main()
