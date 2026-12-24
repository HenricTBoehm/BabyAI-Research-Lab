"""Reproduce ECA-01 readiness checks, not the comparative pilot.

Run from repository root with PYTHONPATH=src. All artifacts are temporary.
Full-horizon checks use one policy and non-roster development seeds; the
output intentionally excludes comparative performance measurements.
"""
from pathlib import Path
import hashlib
import json
import math
import os
import shutil
import sqlite3
import tempfile
import time

from babyai.eca01.experiment import CHECKPOINTS, run
from babyai.eca01.journal import IntegrityError
from babyai.eca01_registry import StudyRegister, make_plan


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def restore(snapshot, destination):
    shutil.copyfile(snapshot, destination)


def audit():
    pilot = make_plan("ECA01-pilot-candidate")
    technical = make_plan("prq-audit", technical=True)
    seed_values = {a[k] for a in pilot["assignments"]
                   for k in ("environment_seed", "policy_seed")}
    technical_seeds = {a[k] for a in technical["assignments"]
                       for k in ("environment_seed", "policy_seed")}
    require(len(pilot["assignments"]) == 160, "Roster size")
    require(len(seed_values) == 80, "Unexpected seed collision")
    require(pilot["interactions_planned"] == 320000, "Roster budget")

    report = {"roster_runs": len(pilot["assignments"]),
              "unique_pilot_seeds": len(seed_values),
              "pilot_technical_seed_overlap": len(seed_values & technical_seeds),
              "full_horizon": {}, "custody": {}}
    with tempfile.TemporaryDirectory(prefix="eca01-prq-") as temp:
        root = Path(temp)
        report["scratch_free_bytes"] = shutil.disk_usage(root).free
        report["sqlite_version"] = sqlite3.sqlite_version
        for index, name in enumerate(("E0", "E1")):
            seeds = (900000001+2*index, 900000002+2*index)
            require(not (set(seeds) & seed_values), "Development seed overlaps roster")
            config = dict(name=name, policy="learning-progress",
                          environment_seed=seeds[0], policy_seed=seeds[1], target=2000)
            db, receipt = root / (name+".sqlite"), root / (name+".json")
            start = time.perf_counter()
            result = run(db, receipt, **config)
            elapsed = time.perf_counter()-start
            require(result["count"] == 2000, "Full horizon")
            require(tuple(result["checkpoints"]) == CHECKPOINTS, "Checkpoint support")
            require(sum(result["action_counts"].values()) == 2000, "Action counts")
            require(sum(result["reason_counts"].values()) == 2000, "Policy reason counts")
            require(result["opportunities_per_action"] == 2000, "Opportunity count")
            for checkpoint in result["checkpoints"].values():
                require(all(math.isfinite(v) for v in checkpoint.values()), "Nonfinite metric")
                require(abs(checkpoint["ce"]-checkpoint["entropy"]-checkpoint["excess"]) < 1e-12,
                        "CE/entropy/KL identity")
                require(checkpoint["excess"] >= -1e-12, "Negative KL")
                require(0 <= checkpoint["coverage"] <= 1, "Coverage domain")
            require(result["final"] == result["checkpoints"][2000], "Final checkpoint")
            auc = sum((b-a)*(result["checkpoints"][a]["excess"]+
                            result["checkpoints"][b]["excess"])/2
                      for a, b in zip(CHECKPOINTS, CHECKPOINTS[1:]))
            require(math.isclose(auc, result["excess_auc"], rel_tol=0, abs_tol=1e-12), "AUC")
            before = (db.read_bytes(), receipt.read_bytes())
            start = time.perf_counter()
            repeat = run(db, receipt, **config)
            replay_time = time.perf_counter()-start
            require(repeat == result, "Full horizon replay identity")
            require((db.read_bytes(), receipt.read_bytes()) == before, "Replay modified artifacts")
            report["full_horizon"][name] = {
                "steps": 2000, "seed_pair": seeds, "checkpoint_invariants": True,
                "exact_replay": True, "write_seconds": round(elapsed, 6),
                "replay_seconds": round(replay_time, 6),
                "db_bytes": db.stat().st_size, "receipt_bytes": receipt.stat().st_size}

        # Genuine coordinated rollback on temporary development run artifacts.
        db, receipt = root/"rollback.sqlite", root/"rollback.json"
        config = dict(name="E1", policy="random", environment_seed=900000005,
                      policy_seed=900000006)
        require(not ({config["environment_seed"], config["policy_seed"]} & seed_values),
                "Development seed overlaps roster")
        early = run(db, receipt, target=8, **config)
        old_db, old_receipt = root/"old.sqlite", root/"old.json"
        shutil.copyfile(db, old_db)
        shutil.copyfile(receipt, old_receipt)
        late = run(db, receipt, target=12, **config)
        witnessed = receipt.read_bytes()
        archived = root/"external-witness-demo.json"
        archived.write_bytes(witnessed)
        restore(old_db, db)
        # Keep later receipt first: mismatch must fail.
        try:
            run(db, receipt, target=8, **config)
        except IntegrityError:
            report["custody"]["db_only_rollback_rejected"] = True
        else:
            raise AssertionError("DB-only rollback accepted")
        restore(old_receipt, receipt)
        result = run(db, receipt, target=8, **config)
        require(result == early, "Expected valid-prefix rollback behavior changed")
        report["custody"]["coordinated_run_rollback_accepted"] = True
        report["custody"]["witness_detects_run_rollback"] = archived.read_bytes() != receipt.read_bytes()
        require(late["head"] != result["head"], "Distinct heads")
        # This is a simulated external witness on the same host, not independent custody.

        # Register rollback also restores a formerly valid disposition history.
        reg_db, reg_receipt = root/"register.sqlite", root/"register.json"
        key = technical["assignments"][0]["run_id"]
        with StudyRegister(reg_db, reg_receipt, technical, create=True) as reg:
            require(reg.report()["counts"]["planned"] == 8, "Initial technical registry")
        reg_old_db, reg_old_receipt = root/"register-old.sqlite", root/"register-old.json"
        shutil.copyfile(reg_db, reg_old_db)
        shutil.copyfile(reg_receipt, reg_old_receipt)
        with StudyRegister(reg_db, reg_receipt, technical) as reg:
            reg.finish(key, "not-run", reason="qualification-only disposal")
            require(reg.report()["counts"]["not-run"] == 1, "Expected disposition")
        reg_witness = reg_receipt.read_bytes()
        restore(reg_old_db, reg_db)
        restore(reg_old_receipt, reg_receipt)
        with StudyRegister(reg_db, reg_receipt, technical) as reg:
            require(reg.report()["counts"]["planned"] == 8, "Rollback result differs")
        report["custody"]["coordinated_register_rollback_accepted"] = True
        report["custody"]["witness_detects_register_rollback"] = reg_witness != reg_receipt.read_bytes()

        # Unapproved candidate plan can be initialized but not started.
        with StudyRegister(root/"candidate.sqlite", root/"candidate.json", pilot, create=True) as reg:
            require(reg.report()["counts"]["planned"] == 160, "Candidate accounting")
            try:
                reg.start(pilot["assignments"][0]["run_id"], root)
            except IntegrityError:
                report["candidate_start_without_reference_rejected"] = True
            else:
                raise AssertionError("Unauthorized candidate start accepted")
            require(reg.report()["register_events"] == 0, "Candidate event introduced")
    return report


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, allow_nan=False))
