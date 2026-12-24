"""PRQ-F02: prospective v2 seed design and custodied register.

Legacy matrices and source manifests remain untouched. Pilot execution is HOLD.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

from . import eca01_registry as legacy
from . import eca01_hardened as hardened
from .eca01.experiment import manifest
from .eca01.journal import canonical, digest
from .eca01_custody import AnchoredJournal, WitnessClient, StdioWitnessClient, require

SCHEMA = "eca01-seeds-v2"
DOMAINS = {"development-v2": 1, "pilot-v2": 2}
STREAMS = ("environment", "policy")
REPLICATES = tuple(range(20))
FIXTURES = ("E0", "E1")
PILOT_ID = "ECA01-pilot-v2-candidate"
DEVELOPMENT_ID = "ECA01-development-v2"
MASK = (1 << 62) - 1


def seed(domain, stream, fixture, replicate):
    """Domain-specific high two bits and SHA-256-derived low 62 bits."""
    require(isinstance(domain,str) and domain in DOMAINS,"Unknown seed namespace")
    require(stream in STREAMS and fixture in FIXTURES and type(replicate) is int
            and replicate in REPLICATES,"Unregistered seed key")
    low = int(digest([SCHEMA,domain,stream,fixture,replicate])[:16],16) & MASK
    return (DOMAINS[domain] << 62) | low


def domain_seeds(domain):
    return {seed(domain,s,f,r) for s in STREAMS for f in FIXTURES for r in REPLICATES}


def historical_inventory():
    """Conservative inventory; include reserved historical design, not just executions."""
    v1 = legacy.assignments("ECA01-pilot-candidate")
    old_roster = sorted({a[k] for a in v1 for k in ("environment_seed","policy_seed")})
    old_technical = sorted({legacy.seed(s,f,0) for s in STREAMS for f in FIXTURES})
    custody = sorted({int(digest([hardened.SCHEMA,"technical",s,f,0])[:16],16)
                      for s in STREAMS for f in FIXTURES})
    return {
        "retired_v1_candidate_all_reserved": old_roster,
        "v1_T13_technical": old_technical,
        "v1_custody_technical": custody,
        "ECA00_and_ECA01_regression_literals": sorted(set(range(8)) | {17,19,42}),
        "ECA01_documented_CLI_smoke": [123,456],
        "PRQ_full_horizon_and_rollback": list(range(900000001,900000007)),
    }


def check_design(additional_known=()):
    """No silent collision resolution; reject prospective design if overlap."""
    inventory = historical_inventory()
    extra = list(additional_known)
    require(all(type(x) is int for x in extra),"Additional seed values must be integers")
    # Python Random uses the absolute value of integer seeds.
    historical = {abs(v) for values in inventory.values() for v in values}
    historical |= {abs(v) for v in extra}
    development,pilot = (domain_seeds(x) for x in DOMAINS)
    require(len(development)==len(pilot)==80,"Within-domain collision")
    require(not development & pilot,"Cross-domain collision")
    require(not development & historical,"Development/history seed collision")
    require(not pilot & historical,"Pilot/history seed collision")
    return {"schema":SCHEMA,"namespace_tags":DOMAINS,"development_namespace_seeds":len(development),
            "pilot_namespace_seeds":len(pilot),"historical_reserved_seeds":len(historical),
            "development_pilot_overlap":0,"development_historical_overlap":0,
            "pilot_historical_overlap":0,"historical_T13_overlap":len(
                set(inventory["retired_v1_candidate_all_reserved"]) & set(inventory["v1_T13_technical"])),
            "inventory_sha256":digest(inventory),"additional_known":sorted(set(extra)),
            "exclusion_sha256":digest(sorted(historical)),
            "scope":"repository and documented development inventory; not unknown external runs"}


def roster(study_id,*,technical=False):
    check_design()
    base = legacy.make_plan(study_id,technical=technical)
    domain = "development-v2" if technical else "pilot-v2"
    rows = []
    for assignment in base["assignments"]:
        a = dict(assignment)
        for stream in STREAMS:
            a[stream+"_seed"] = seed(domain,stream,a["fixture"],a["replicate"])
        a["seed_namespace"] = domain
        rows.append(a)
    return rows


def roster_csv(rows):
    import io
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf,fieldnames=[*rows[0],"initial_state"],lineterminator="\n")
    writer.writeheader()
    for a in rows:
        writer.writerow({**a,"initial_state":"planned"})
    return buf.getvalue()


def binding(domain,additional_known=()):
    checks=check_design(additional_known)
    return {"schema":SCHEMA,"domain":domain,"algorithm":"sha256-first64-mask62-or-domain-tag",
            "source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "inventory_sha256":checks["inventory_sha256"],"exclusion_sha256":checks["exclusion_sha256"],
            "additional_known":checks["additional_known"]}


def make_plan(study_id,store_id,custodian_uid,*,technical=False,additional_known=()):
    plan = hardened.make_plan(study_id,store_id,custodian_uid,technical=technical)
    domain = "development-v2" if technical else "pilot-v2"
    rows = roster(study_id,technical=technical)
    plan["assignments"] = rows
    meta = binding(domain,additional_known)
    meta["roster_sha256"] = digest(rows)
    meta["disposition"] = "technical-only" if technical else "prospective-not-approved"
    plan["seed_design"] = meta
    for a in rows:
        cfg = manifest(a["fixture"],a["policy"],a["environment_seed"],a["policy_seed"])
        cfg["custody"] = plan["manifests"][a["run_id"]]["custody"]
        cfg["seed_design"] = dict(meta)
        plan["manifests"][a["run_id"]] = cfg
    return legacy.normalized(plan)


def validate_plan(plan,client):
    require("seed_design" in plan,"Not a v2 seed-separated plan")
    require(plan["custody"]["store_id"]==client.store_id and
            plan["custody"]["custodian_uid"]==client.uid,"Pinned custodian mismatch")
    expected = make_plan(plan["study_id"],client.store_id,client.uid,
                         technical=plan["purpose"]=="technical-test",
                         additional_known=plan["seed_design"]["additional_known"])
    require(canonical(expected)==canonical(plan),"Seed design, plan or source identity mismatch")
    return expected


class SeedSeparatedRegister(hardened.HardenedRegister):
    """V2 custody register using original monotone lifecycle and gated runner."""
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    transport=parser.add_mutually_exclusive_group()
    transport.add_argument("--socket")
    transport.add_argument("--broker")
    parser.add_argument("--store-id")
    parser.add_argument("--custodian-uid",type=int)
    sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("verify")
    p.add_argument("--known-seed",type=int,action="append",default=[])
    p=sub.add_parser("roster")
    p.add_argument("--technical",action="store_true")
    p=sub.add_parser("plan")
    p.add_argument("--study-id",required=True)
    p.add_argument("--technical",action="store_true")
    p.add_argument("--known-seed",type=int,action="append",default=[])
    for command in ("init","status","start","run","finish"):
        p=sub.add_parser(command)
        p.add_argument("--plan",type=Path,required=True)
        p.add_argument("--db",type=Path,required=True)
        p.add_argument("--receipt",type=Path,required=True)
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
    if args.command=="verify":
        print(json.dumps(check_design(args.known_seed),indent=2))
        return
    if args.command=="roster":
        sys.stdout.write(roster_csv(roster(DEVELOPMENT_ID if args.technical else PILOT_ID,
                                            technical=args.technical)))
        return
    if not (args.socket or args.broker) or args.store_id is None or args.custodian_uid is None:
        parser.error("Custody transport, pinned store ID and custodian UID required")
    client=(WitnessClient(args.socket,args.store_id,args.custodian_uid) if args.socket else
            StdioWitnessClient([args.broker],args.store_id,args.custodian_uid))
    if args.command=="plan":
        print(json.dumps(make_plan(args.study_id,client.store_id,client.uid,technical=args.technical,additional_known=args.known_seed),indent=2))
        return
    plan=json.loads(args.plan.read_text())
    with SeedSeparatedRegister(args.db,args.receipt,plan,client,create=args.command=="init") as register:
        if args.command=="start":
            register.start(args.run_id,args.artifacts)
        elif args.command=="run":
            print(json.dumps(register.run_assignment(args.run_id,args.target,create=args.create),indent=2))
            return
        elif args.command=="finish":
            register.finish(args.run_id,args.state,args.artifacts,args.reason)
        print(json.dumps(register.report(),indent=2))


if __name__=="__main__":
    main()
