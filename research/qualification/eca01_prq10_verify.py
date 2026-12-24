"""Read-only verifier of the dated PRQ-10 HOLD snapshot, never a release gate."""
import hashlib
import json
from pathlib import Path
import sys

from babyai import eca01_analysis as analysis, eca01_seed_namespace as seeds
from babyai.eca01.journal import digest

ROOT = Path(__file__).resolve().parents[2]
REGISTER = "research/ECA-01-PRQ-10-Readiness-Register-v0.1.0.json"
FREEZE = "research/ECA-01-PRQ-05-Seed-Freeze-v2.json"
BASE_COMMIT = "d3b1fc492e27122760bbd1297a2f50b0da73570d"
BASE_TREE = "d0bb7392d504e0fa39c1912727a9aa8fb9b28018"
SNAPSHOT_SHA256 = "2333aaaf50e5d3f25f2d9de46194c7dcd983af92f32d20ab2fa16240d854f2cf"
EXPECTED_STATUS = ["PASS-TECHNICAL"]*4+["FROZEN","PASS-TECHNICAL"]+["HOLD"]*4
GROUPS = {"OC":(12,"PRQ-07"), "RQ":(7,"PRQ-08"), "SQ":(5,"PRQ-09"), "REL":(7,"PRQ-10")}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def object_id(kind, data):
    return hashlib.sha1(f"{kind} {len(data)}\0".encode()+data).hexdigest()


def tree_id(items):
    """Reconstruct Git tree from regular-file blob IDs, without invoking Git."""
    tree = {}
    for item in items:
        parts = item["path"].split("/")
        require(all(p not in ("",".","..") for p in parts), "Unsafe path")
        node = tree
        for part in parts[:-1]:
            node = node.setdefault(part,{})
            require(isinstance(node,dict),"Path collision")
        require(parts[-1] not in node,"Duplicate path")
        require(item["mode"]=="100644","Unexpected mode")
        node[parts[-1]] = item["git_blob"]

    def build(node):
        encoded = []
        for name,value in sorted(node.items(), key=lambda pair: pair[0]+("/" if isinstance(pair[1],dict) else "")):
            is_dir = isinstance(value,dict)
            mode = "40000" if is_dir else "100644"
            sha = build(value) if is_dir else value
            require(len(sha)==40,"Malformed Git object ID")
            encoded.append(f"{mode} {name}\0".encode()+bytes.fromhex(sha))
        return object_id("tree",b"".join(encoded))
    return build(tree)


def verify(root=ROOT, record=None):
    root=Path(root).resolve()
    if record is None:
        record=json.loads((root/REGISTER).read_text())
    require(record["schema"]=="eca01-prq10-hold-register-v1"
            and record["disposition"]=="HOLD-NOT-AUTHORIZED"
            and record["pilot_authorized"] is False
            and record["owner_release_reference"] is None,"Not the HOLD snapshot")
    require(record["target_host"] is None and record["candidate_operational_plan_sha256"] is None
            and record["final_analysis_contract_sha256"] is None
            and record["pilot_orchestrator_qualified"] is False,"Operational authority unexpectedly present")
    require(record["roles"]=={"owner":"htb","operator":None,"custodian":None,
            "independent_operational_reviewer":None,"independent_scientific_reviewer":None},
            "Unexpected role designation")
    base=record["bound_main"]
    require(base=={"commit":BASE_COMMIT,"tree":BASE_TREE,"ci_run":51542475183,
                   "ci_conclusion":"success","blob_count":55},"Baseline changed")
    items=record["baseline_inventory"]
    require(len(items)==55 and tree_id(items)==BASE_TREE,"Baseline tree mismatch")
    for item in items:
        p=root/item["path"]
        require(p.is_relative_to(root) and p.resolve()==p and p.is_file(),"Unsafe baseline file")
        data=p.read_bytes()
        require(object_id("blob",data)==item["git_blob"]
                and hashlib.sha256(data).hexdigest()==item["sha256"],
                "Baseline content mismatch: "+item["path"])

    gates=record["gates"]
    require([g["id"] for g in gates]==[f"PRQ-{i:02}" for i in range(1,11)]
            and [g["status"] for g in gates]==EXPECTED_STATUS,"Gate identity/status changed")
    obligations=record["obligations"]
    expected={f"{prefix}{i:02}":gate for prefix,(n,gate) in GROUPS.items() for i in range(1,n+1)}
    by={o["id"]:o for o in obligations}
    require(len(obligations)==len(expected) and set(by)==set(expected),"Missing/duplicate obligation")
    for k,o in by.items():
        require(o["gate"]==expected[k] and o["status"]=="OPEN"
                and o["evidence_reference"] is None and o["review_reference"] is None,
                "Unexpected obligation closure: "+k)
        deps=o["depends_on"]
        require(type(deps) is list and len(set(deps))==len(deps)
                and set(deps)<=set(by) and k not in deps,"Invalid dependencies: "+k)
    resolved=set()
    while len(resolved)<len(by):
        ready={k for k,o in by.items() if k not in resolved and set(o["depends_on"])<=resolved}
        require(ready,"Cyclic dependencies")
        resolved |= ready

    # Read-only reproduction: roster metadata/rules only, no plan enrollment or execution.
    freeze=json.loads((root/FREEZE).read_text())
    design=record["design"]
    require(freeze["decision_id"]==design["seed_freeze_decision"]=="ECA-01-PRQ05-2026-12-24"
            and freeze["disposition"]=="FROZEN" and freeze["pilot_authorized"] is False,
            "Seed approval scope changed")
    require(design=={"study_id":seeds.PILOT_ID,"runs":160,"steps_per_run":2000,
            "planned_interactions":320000,"development_qualification_runs":16,
            "development_qualification_interactions":32000,
            "seed_freeze_decision":freeze["decision_id"],
            "resource_caps":{"max_machine_seconds":None,"max_retained_bytes":None,"max_peak_bytes":None}},
            "Design or unapproved caps changed")
    for item in freeze["artifacts"]:
        data=(root/item["path"]).read_bytes()
        require(object_id("blob",data)==item["git_blob"]
                and hashlib.sha256(data).hexdigest()==item["raw_sha256"],"Frozen artifact mismatch")
    pilot=seeds.roster(seeds.PILOT_ID)
    dev=seeds.roster(seeds.DEVELOPMENT_ID,technical=True)
    require(len(pilot)==160 and sum(a["target"] for a in pilot)==320000
            and all(a["target"]==2000 for a in pilot),"Roster budget mismatch")
    checks=seeds.check_design(freeze["design"]["additional_known"])
    require(freeze["canonical_digests"]=={
        "pilot_roster":digest(pilot),"development_roster":digest(dev),
        "historical_inventory":checks["inventory_sha256"],
        "exclusion_set":checks["exclusion_sha256"]},"Seed canonical digest mismatch")
    require((root/"research/ECA-01-PRQ-F02-Pilot-Roster-v2-CANDIDATE.csv").read_bytes()
            ==seeds.roster_csv(pilot).encode()
            and (root/"research/ECA-01-PRQ-F02-Development-Roster-v2.csv").read_bytes()
            ==seeds.roster_csv(dev).encode(),"Roster reproduction mismatch")
    require(json.loads((root/"research/ECA-01-PRQ-F02-Historical-Seed-Inventory.json").read_text())
            ==seeds.historical_inventory(),"Seed inventory mismatch")
    require(json.loads((root/"research/ECA-01-PRQ-09-Decision-Rules-v0.1.0-CANDIDATE.json").read_text())
            ==analysis.RULES,"Candidate rules mismatch")
    require((root/"research/ECA-01-PRQ-09-Execution-Order-v0.1.0-CANDIDATE.csv").read_bytes()
            ==analysis.order_csv(pilot).encode(),"Order reproduction mismatch")
    # Pin the complete snapshot, including prose, dependencies and null references.
    require(digest(record)==SNAPSHOT_SHA256,"Documentary snapshot changed; new review required")
    return {"documentary_verification":"PASS","decision":"HOLD-NOT-AUTHORIZED",
            "baseline_blobs":len(items),"technical_pass":5,"seed_frozen":1,"hold":4,
            "open_obligations":len(by),"pilot_authorized":False,
            "pilot_interactions_executed_by_verifier":0,
            "independent_evidence_authenticated":False}


if __name__=="__main__":
    try:
        print(json.dumps(verify(),indent=2))
    except (ValueError,TypeError,KeyError,OSError) as exc:
        print("HOLD — verification failed: "+str(exc),file=sys.stderr)
        sys.exit(1)
