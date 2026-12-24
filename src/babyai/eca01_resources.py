"""PRQ-08: offline development-only operational resource instrumentation.

No pilot execution path or resource approval. Logical bytes, not disk blocks/RAM.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import sqlite3
import tempfile
import time

from . import eca01_analysis as analysis, eca01_hardened as hardened
from . import eca01_registry as legacy, eca01_seed_namespace as seeds
from .eca01.experiment import LIMIT, manifest
from .eca01.journal import canonical, digest
from .eca01_custody import AnchoredJournal, WitnessClient, StdioWitnessClient, fsync_dir, require

SCHEMA = "eca01-prq08-resource-v1"
PHASES = ("write", "replay", "archive")


def exclusive_json(path, value):
    with path.open("x", encoding="utf-8") as out:
        out.write(canonical(value) + "\n")
        out.flush()
        os.fsync(out.fileno())
    fsync_dir(path.parent)


def inventory(root):
    """Boundary snapshot of one private root; reject aliasing."""
    total = 0
    for path in root.rglob("*"):
        require(not path.is_symlink(), "Symlink in measured root")
        if path.is_file():
            stat = path.stat()
            require(stat.st_nlink == 1, "Hard link in measured root")
            total += stat.st_size
        else:
            require(path.is_dir(), "Special file in measured root")
    return total


class Meter:
    """Sequential elapsed wall time and durable phase evidence, not CPU time."""
    def __init__(self, root, min_free_bytes=0):
        self.root = root
        self.log = root / "measurement.jsonl"
        self.origin = time.perf_counter_ns()
        self.peak = 0
        self.rows = []
        self.starts = []
        self.started = []
        self.min_free_bytes = min_free_bytes
        require(type(min_free_bytes) is int and min_free_bytes >= 0, "Invalid free-space floor")
        with self.log.open("x"):
            pass
        fsync_dir(root)

    def event(self, **data):
        data["elapsed_ns"] = time.perf_counter_ns() - self.origin
        with self.log.open("a", encoding="utf-8") as out:
            out.write(canonical(data) + "\n")
            out.flush()
            os.fsync(out.fileno())
        self.peak = max(self.peak, inventory(self.root))

    def phase(self, key, name, fn):
        self.event(event="phase-intent", run_id=key, phase=name)
        start = time.perf_counter_ns()
        try:
            require(shutil.disk_usage(self.root).free >= self.min_free_bytes,
                    "Free-space floor breached")
            value = fn()
        except BaseException as exc:
            self.event(event="phase-failure", run_id=key, phase=name,
                       duration_ns=time.perf_counter_ns()-start, error=type(exc).__name__)
            raise
        ns = time.perf_counter_ns()-start
        self.event(event="phase-completed", run_id=key, phase=name, duration_ns=ns)
        return value, ns / 1e9

    def begin(self, key):
        require(key not in self.starts, "Repeated resource attempt")
        self.starts.append(key)
        self.event(event="start-intent", run_id=key, attempt_order=len(self.starts))

    def finish(self, row):
        self.event(event="cost-row", row=row)
        self.rows.append(row)

    def result(self):
        retained = inventory(self.root)
        total = sum(r[k] for r in self.rows for k in ("db_bytes","receipt_bytes","archive_bytes"))
        require(retained >= total, "Local retained inventory incomplete")
        elapsed = (time.perf_counter_ns()-self.origin)/1e9
        measured = sum(r[p+"_seconds"] for r in self.rows for p in PHASES)
        return {"runs": self.rows, "observed_start_intents": self.starts,
                "observed_successful_start_order":self.started,
                "local_retained_bytes_before_report": retained,
                "local_shared_retained_bytes_before_report": retained-total,
                "local_sampled_peak_bytes_lower_bound": max(self.peak,retained),
                "elapsed_seconds_before_report": elapsed,
                "local_shared_elapsed_seconds_before_report": max(0,elapsed-measured),
                "peak_bytes": None, "shared_machine_seconds": None,
                "shared_retained_bytes": None}


def archive_verified(root, dest, assignment, evidence):
    """Exclusive durable verified byte copies of replay-qualified originals."""
    dest.mkdir()
    fsync_dir(dest.parent)
    paths = legacy._artifact_paths(root, assignment)[:2]
    written = 0
    for src in paths:
        expected = evidence["artifacts"][src.name]
        target = dest / src.name
        require(src.stat().st_size == expected["size"] and legacy._sha(src) == expected["sha256"],
                "Source changed after replay")
        with src.open("rb") as inp, target.open("xb") as out:
            shutil.copyfileobj(inp, out)
            out.flush()
            os.fsync(out.fileno())
        require(target.stat().st_size == expected["size"] and legacy._sha(target) == expected["sha256"]
                and legacy._sha(src) == expected["sha256"], "Archive verification failed")
        written += target.stat().st_size
    fsync_dir(dest)
    return written


def measure(meter, assignment, sequence, start, write, replay, artifact_root, archive_root):
    key = assignment["run_id"]
    meter.begin(key)
    meter.phase(key, "start", start)
    meter.event(event="started", run_id=key)
    meter.started.append(key)
    _, w = meter.phase(key, "write", write)
    evidence, r = meter.phase(key, "replay", replay)
    def archive():
        dest = archive_root/key
        size = archive_verified(artifact_root,dest,assignment,evidence)
        exclusive_json(dest/"verification.json",{
            "run_id":key,"target":assignment["target"],
            "verified_count":evidence["verified_count"],
            "run_head":evidence["summary"]["head"],
            "artifacts":evidence["artifacts"],
            "receipt_snapshot":evidence["receipt_snapshot"]})
        return size
    size, a = meter.phase(key, "archive", archive)
    row = {"run_id": key, "run_head": evidence["summary"]["head"], "sequence": sequence,
           "write_seconds": w, "replay_seconds": r, "archive_seconds": a,
           "db_bytes": evidence["artifacts"][assignment["db"]]["size"],
           "receipt_bytes": evidence["artifacts"][assignment["receipt"]]["size"],
           "archive_bytes": size}
    meter.finish(row)
    return row


def probe_plan(study_id, client, target, replicate):
    """Separate development-only full-horizon sizing; no T13/pilot register."""
    require(type(target) is int and 1 <= target <= LIMIT, "Probe target out of bounds")
    require(type(replicate) is int and 1 <= replicate <= 19, "Probe replicate out of bounds")
    legacy.make_plan(study_id, technical=True)  # safe identifier
    seeds.check_design()
    rows = legacy.assignments(study_id, (replicate,), target)
    configs = {}
    meta = seeds.binding("development-v2")
    for a in rows:
        a["seed_namespace"] = "development-v2"
        for stream in seeds.STREAMS:
            a[stream+"_seed"] = seeds.seed("development-v2",stream,a["fixture"],replicate)
        cfg = manifest(a["fixture"],a["policy"],a["environment_seed"],a["policy_seed"])
        cfg["seed_design"] = {**meta,"disposition":"resource-probe-only"}
        cfg["custody"] = {"schema":hardened.SCHEMA,"store_id":client.store_id,
                          "custodian_uid":client.uid,"sources":hardened.source_hashes(),
                          "stream":"resource-probe:"+a["run_id"]}
        configs[a["run_id"]] = cfg
    return {"schema":SCHEMA,"purpose":"development-resource-probe-only","study_id":study_id,
            "assignments":rows,"manifests":configs}


def qualify(root, study_id, client, host_id, *, mode="mini", target=8, replicate=1,
            min_free_bytes=0):
    """Single fresh root, serial attempts, no retries, no pilot seeds accepted."""
    require(isinstance(host_id,str) and host_id.strip(), "Missing measurement host ID")
    require(study_id.startswith("PRQ08-"), "Dedicated PRQ08 study ID required")
    require(mode in ("mini","probe"), "Unknown qualification mode")
    require(mode != "mini" or target == 8, "Mini plan target is fixed")
    plan = (seeds.make_plan(study_id,client.store_id,client.uid,technical=True) if mode=="mini"
            else probe_plan(study_id,client,target,replicate))
    root = Path(root).absolute()
    root.mkdir(mode=0o700)  # fail if exists; no overwrite/resume
    fsync_dir(root.parent)
    artifacts, archive, scratch = (root/name for name in ("originals","archive","scratch"))
    for d in (artifacts,archive,scratch):
        d.mkdir()
    fsync_dir(root)
    meter = Meter(root,min_free_bytes)
    exclusive_json(root/"plan.json",plan)
    meter.event(event="qualification-start", mode=mode, plan_sha256=digest(plan),
                host_id=host_id, store_id=client.store_id, custodian_uid=client.uid)
    # CLI is single-threaded; put replay's temporary backup under the measured root.
    prior = tempfile.tempdir
    tempfile.tempdir = str(scratch)
    try:
        if mode == "mini":
            with seeds.SeedSeparatedRegister(root/"register.sqlite",root/"register.json",
                                             plan,client,create=True) as reg:
                for i,a in enumerate(plan["assignments"],1):
                    key=a["run_id"]
                    def replay():
                        reg.finish(key,"completed",artifacts)
                        return reg.entries[key]["evidence"]
                    measure(meter,a,i,lambda:reg.start(key,artifacts),
                            lambda:reg.run_assignment(key,a["target"],create=True),
                            replay,artifacts,archive)
                report=reg.report()
                exclusive_json(root/"register-report.json",report)
                register_head=report["register_head"]
        else:
            register_head=None
            for i,a in enumerate(plan["assignments"],1):
                cfg=plan["manifests"][a["run_id"]]
                stream=cfg["custody"]["stream"]
                db,receipt,_=legacy._artifact_paths(artifacts,a)
                def write():
                    with AnchoredJournal(db,receipt,cfg,client,stream,create=True) as journal:
                        hardened._execute(journal,cfg,a["target"])
                def start():
                    require(client.head(stream) is None,"Probe stream already enrolled")
                measure(meter,a,i,start,write,
                        lambda:hardened.completed_evidence(artifacts,a,cfg,client),artifacts,archive)
        meter.event(event="qualification-completed")
        result={"schema":SCHEMA,"disposition":"development-only-not-operationally-qualified",
                "plan_sha256":digest(plan),"register_head":register_head,
                "measurement_host_id":host_id,"mode":mode,"target":target,
                "transport":type(client).__name__,"python":platform.python_version(),
                "platform":platform.platform(),"sqlite":sqlite3.sqlite_version,
                "instrumentation_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "min_free_bytes":min_free_bytes,**meter.result()}
        exclusive_json(root/"resource-inventory.json",result)
        return result
    except BaseException as exc:
        meter.event(event="qualification-stopped",error=type(exc).__name__)
        raise
    finally:
        tempfile.tempdir=prior


def validated_cost_envelope(plan, contract, report, *, rows, observed_start_order, host_id,
                            shared_seconds, shared_bytes, peak_bytes, peak_evidence):
    """Validate eventual PRQ-09 format; caller must independently attest inputs.
    Never convert development inventories or sampled peaks to pilot evidence.
    No run execution, approval or independent evidence authentication here.
    """
    require(isinstance(peak_evidence,str) and peak_evidence.strip(), "Peak evidence reference required")
    analysis.validate_contract(plan,contract)
    observed=analysis.validate_report(plan,report)
    result={"plan_sha256":digest(plan),"contract_sha256":digest(contract),
            "register_head":report["register_head"],"measurement_host_id":host_id,
            "runs":rows,"observed_start_order":observed_start_order,
            "shared_machine_seconds":shared_seconds,"shared_retained_bytes":shared_bytes,
            "peak_bytes":peak_bytes,"peak_evidence_reference":peak_evidence}
    _, totals=analysis.costs_by_run(plan,contract,report,observed,result)
    require(all(r["run_id"] in observed_start_order for r in rows),
            "Cost row missing confirmed start")
    require(all(observed[k]["state"] not in ("planned","not-run")
                for k in observed_start_order), "Start order conflicts with register state")
    require(totals["peak_bytes"] >= totals["total_retained_bytes"], "Peak below retained total")
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    transport=parser.add_mutually_exclusive_group(required=True)
    transport.add_argument("--socket")
    transport.add_argument("--broker")
    parser.add_argument("--store-id",required=True)
    parser.add_argument("--custodian-uid",required=True,type=int)
    parser.add_argument("--root",required=True,type=Path)
    parser.add_argument("--study-id",required=True)
    parser.add_argument("--host-id",required=True)
    parser.add_argument("--mode",choices=("mini","probe"),default="mini")
    parser.add_argument("--target",type=int,default=8)
    parser.add_argument("--replicate",type=int,default=1)
    parser.add_argument("--min-free-bytes",type=int,required=True)
    args=parser.parse_args()
    client=(WitnessClient(args.socket,args.store_id,args.custodian_uid) if args.socket else
            StdioWitnessClient([args.broker],args.store_id,args.custodian_uid))
    result=qualify(args.root,args.study_id,client,args.host_id,mode=args.mode,
                   target=args.target,replicate=args.replicate,min_free_bytes=args.min_free_bytes)
    print(canonical(result))


if __name__=="__main__":
    main()
