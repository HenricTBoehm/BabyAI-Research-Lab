"""ECA-01 T13: prespecified study accounting, deliberately not a study runner."""
import argparse
from collections import Counter
from contextlib import closing
import fcntl
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import tempfile

from .eca01.experiment import LIMIT, manifest, run
from .eca01.fixtures import VERSIONS
from .eca01.journal import Journal, IntegrityError, canonical, digest
from .eca01.learner import POLICIES

SCHEMA = "eca01-study-register-v1"
TERMINAL = ("completed", "failed", "incomplete", "not-run")
STATES = ("planned", "started", *TERMINAL)


def normalized(value):
    return json.loads(canonical(value))


def seed(stream, fixture, replicate):
    """Common seed within a fixture/replicate across arms, distinct streams."""
    return int(digest([SCHEMA, stream, fixture, replicate])[:16], 16)


def assignments(study_id, replicates=tuple(range(20)), budget=LIMIT):
    result = []
    for replicate in replicates:
        for fixture in VERSIONS:
            for policy in POLICIES:
                identity = f"{study_id}-r{replicate:02d}-{fixture}-{policy}"
                result.append({"run_id": identity, "replicate": replicate,
                               "fixture": fixture, "policy": policy, "target": budget,
                               "environment_seed": seed("environment", fixture, replicate),
                               "policy_seed": seed("policy", fixture, replicate),
                               "db": identity+".sqlite", "receipt": identity+".receipt.json"})
    return result


def make_plan(study_id, approval_reference=None, *, technical=False):
    """The pilot design is fixed; a separate miniature plan is for unit tests."""
    if not isinstance(study_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", study_id):
        raise ValueError("Invalid study ID")
    if approval_reference is not None and (not isinstance(approval_reference, str)
                                            or not approval_reference.strip()):
        raise ValueError("Approval reference must be nonempty or null")
    if type(technical) is not bool:
        raise ValueError("Invalid technical flag")
    roster = assignments(study_id, (0,), 8) if technical else assignments(study_id)
    configs = {a["run_id"]: manifest(a["fixture"], a["policy"], a["environment_seed"],
                                     a["policy_seed"]) for a in roster}
    # All source/config identities are bound. The existing learner manifest
    # remains unchanged: this module lives outside babyai.eca01.
    return normalized({"schema": SCHEMA, "study_id": study_id,
                       "purpose": "technical-test" if technical else "pilot-candidate",
                       "approval_reference": approval_reference,
                       "registry_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                       "assignments": roster, "manifests": configs,
                       "interactions_planned": sum(a["target"] for a in roster)})


def validate_plan(plan):
    expected = make_plan(plan["study_id"], plan["approval_reference"],
                         technical=plan["purpose"] == "technical-test")
    if canonical(plan) != canonical(expected):
        raise IntegrityError("Plan differs from fixed design or source/runtime identity")
    return expected


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _artifact_paths(root, assignment):
    root = Path(root).resolve()
    db, receipt = root / assignment["db"], root / assignment["receipt"]
    # Fixed paths, no symlink or hard-link aliasing between assignments.
    for path in (db, receipt):
        if path.is_symlink() or (path.exists() and
                                 (not path.is_file() or path.stat().st_nlink != 1)):
            raise IntegrityError("Unsafe artifact path")
    lock = Path(str(db)+".lock")
    if lock.is_symlink() or (lock.exists() and
                             (not lock.is_file() or lock.stat().st_nlink != 1)):
        raise IntegrityError("Unsafe lock path")
    return db, receipt, lock


def collect_evidence(root, assignment, expected_manifest, *, require_complete):
    """Capture immutable evidence of observed artifacts, without training originals.

    Successful classification needs exact replay on a temporary SQLite backup.
    Failed/incomplete records retain inventory and uncertainty, not inferred metrics.
    """
    db, receipt, lock = _artifact_paths(root, assignment)
    if not db.parent.is_dir():
        raise ValueError("Artifact root must exist")
    with lock.open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        inventory = {p.name: ({"sha256": _sha(p), "size": p.stat().st_size}
                               if p.exists() else None) for p in (db, receipt)}
        evidence = {"artifacts": inventory, "verified_count": None,
                    "receipt_snapshot": None, "summary": None, "inventory_error": None}
        if receipt.exists():
            # Preserve the raw receipt as text (even malformed text is evidence).
            evidence["receipt_snapshot"] = receipt.read_bytes().hex()
        if not require_complete:
            return evidence
        if not db.exists() or not receipt.exists():
            raise IntegrityError("Completed run requires both artifacts")
        with tempfile.TemporaryDirectory() as temp:
            copy_db, copy_receipt = Path(temp)/"copy.db", Path(temp)/"copy.json"
            # URI access is read-only on the source; SQLite backup includes
            # committed WAL data. Cooperating writer is excluded by the lock.
            with closing(sqlite3.connect(db.as_uri()+"?mode=ro", uri=True)) as source:
                with closing(sqlite3.connect(copy_db)) as dest:
                    source.backup(dest)
            copy_receipt.write_bytes(receipt.read_bytes())
            with closing(sqlite3.connect(copy_db)) as conn:
                rows = conn.execute("SELECT manifest,count,head FROM meta").fetchall()
            target = assignment["target"]
            if len(rows) != 1 or rows[0][0] != canonical(expected_manifest) or rows[0][1] != target:
                raise IntegrityError("Run identity or exact budget mismatch")
            # run() cannot append here: count has to equal target beforehand;
            # its Journal verifies count, head, chain and receipt before replay.
            summary = run(copy_db, copy_receipt, name=assignment["fixture"],
                          policy=assignment["policy"], environment_seed=assignment["environment_seed"],
                          policy_seed=assignment["policy_seed"], target=target)
            if (summary["count"] != target or summary["head"] != rows[0][2]
                    or canonical(summary["manifest"]) != canonical(expected_manifest)):
                raise IntegrityError("Replay summary mismatch")
            if inventory != {p.name: ({"sha256": _sha(p), "size": p.stat().st_size}
                                      if p.exists() else None) for p in (db, receipt)}:
                raise IntegrityError("Source artifacts changed during evidence collection")
            # Run contains integer dictionary keys in checkpoints and counts.
            evidence["summary"] = normalized(summary)
            evidence["verified_count"] = target
        return evidence


class StudyRegister:
    """One immutable assignment list, one monotone disposition per run.

    Journal events are the authoritative transition log. No retry, no deletion,
    no replacing a terminal disposition, no selection of only successful runs.
    """
    def __init__(self, db, receipt, plan, *, create=False):
        self.plan = validate_plan(plan)
        db, receipt = Path(db), Path(receipt)
        if create:
            if db.exists() or receipt.exists():
                raise IntegrityError("Study register already exists or is inconsistent")
        elif not db.is_file() or not receipt.is_file():
            raise IntegrityError("Study register or receipt missing")
        self.roster = {a["run_id"]: a for a in self.plan["assignments"]}
        self.entries = {key: {"state": "planned", "reason": None, "evidence": None, "artifact_root": None}
                        for key in self.roster}
        self.journal = Journal(db, receipt, self.plan)
        try:
            for event in self.journal.events:
                self._apply(event)
        except BaseException:
            self.journal.close()
            raise

    def _apply(self, event, *, check_only=False):
        if set(event) != {"run_id", "state", "reason", "evidence", "artifact_root"}:
            raise IntegrityError("Malformed register event")
        key, state = event["run_id"], event["state"]
        if key not in self.entries:
            raise IntegrityError("Unassigned run")
        old = self.entries[key]["state"]
        if (old, state) not in {("planned", "started"), ("planned", "not-run"),
                               *(("started", x) for x in TERMINAL if x != "not-run")}:
            raise IntegrityError(f"Forbidden disposition transition: {old} -> {state}")
        reason, evidence, root = event["reason"], event["evidence"], event["artifact_root"]
        if state in ("failed", "incomplete", "not-run"):
            if not isinstance(reason, str) or not reason.strip():
                raise IntegrityError("Explicit failure/omission reason required")
        elif reason is not None:
            raise IntegrityError("Unexpected reason")
        if state == "started":
            if not isinstance(root, str) or not Path(root).is_absolute():
                raise IntegrityError("Absolute artifact root required")
            if self.plan["purpose"] != "technical-test" and not self.plan["approval_reference"]:
                raise IntegrityError("Pilot authorization reference absent")
        if state == "not-run" and root is not None:
            raise IntegrityError("Unstarted disposition cannot bind an artifact root")
        if old == "started" and root != self.entries[key]["artifact_root"]:
            raise IntegrityError("Artifact root changed")
        if state in ("started", "not-run"):
            if evidence is not None:
                raise IntegrityError("Unexpected artifact evidence")
        else:
            if not isinstance(evidence, dict) or set(evidence) != {
                    "artifacts", "verified_count", "receipt_snapshot", "summary", "inventory_error"}:
                raise IntegrityError("Missing or malformed artifact inventory")
            assignment = self.roster[key]
            if set(evidence["artifacts"]) != {assignment["db"], assignment["receipt"]}:
                raise IntegrityError("Artifact names mismatch")
            if state == "completed":
                summary = evidence["summary"]
                if (evidence["verified_count"] != assignment["target"] or not isinstance(summary, dict)
                        or summary.get("count") != assignment["target"]
                        or summary.get("manifest") != self.plan["manifests"][key]
                        or summary.get("disposition") != "target-reached"):
                    raise IntegrityError("Completion not bound to exact assignment")
                snapshot = evidence["receipt_snapshot"]
                expected = {"config": digest(self.plan["manifests"][key]),
                            "count": assignment["target"], "head": summary.get("head")}
                if snapshot is None or json.loads(bytes.fromhex(snapshot)) != expected:
                    raise IntegrityError("Receipt snapshot mismatch")
                if evidence["inventory_error"] is not None or any(v is None for v in evidence["artifacts"].values()):
                    raise IntegrityError("Completed artifact missing")
                receipt_info = evidence["artifacts"][assignment["receipt"]]
                raw = bytes.fromhex(snapshot)
                if (receipt_info["sha256"] != hashlib.sha256(raw).hexdigest()
                        or receipt_info["size"] != len(raw)):
                    raise IntegrityError("Receipt inventory mismatch")
            elif evidence["verified_count"] is not None or evidence["summary"] is not None:
                raise IntegrityError("Unverified outcomes may not carry metrics")
        if not check_only:
            self.entries[key] = {"state": state, "reason": reason, "evidence": evidence, "artifact_root": root}

    def _record(self, key, state, reason=None, evidence=None, root=None):
        event = {"run_id": key, "state": state, "reason": reason, "evidence": evidence, "artifact_root": root}
        self._apply(event, check_only=True)
        self.journal.append(event)
        self._apply(event)

    def start(self, key, root):
        if key not in self.roster:
            raise IntegrityError("Unassigned run")
        db, receipt, lock = _artifact_paths(root, self.roster[key])
        if not db.parent.is_dir():
            raise ValueError("Artifact root must exist")
        with lock.open("a") as guard:
            fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if db.exists() or receipt.exists():
                raise IntegrityError("Assignment artifacts already exist before start")
            self._record(key, "started", root=str(db.parent))

    def finish(self, key, state, root=None, reason=None):
        if state not in TERMINAL:
            raise ValueError("Unknown terminal disposition")
        if key not in self.roster:
            raise IntegrityError("Unassigned run")
        expected = "planned" if state == "not-run" else "started"
        if self.entries[key]["state"] != expected:
            raise IntegrityError("Run not eligible for terminal disposition")
        if state == "not-run":
            if root is not None:
                raise ValueError("not-run does not accept artifacts")
            evidence = None
        else:
            if root is None:
                raise ValueError("Artifact root is required")
            root = str(Path(root).resolve())
            if root != self.entries[key]["artifact_root"]:
                raise IntegrityError("Artifact root changed")
            try:
                evidence = collect_evidence(root, self.roster[key], self.plan["manifests"][key],
                                            require_complete=state == "completed")
            except BlockingIOError:
                raise  # A cooperating writer may still be active.
            except (OSError, ValueError, IntegrityError) as exc:
                if state == "completed":
                    raise
                # A failed storage device must not erase the failed assignment.
                # Explicitly unknown inventory, not a claim that files are absent.
                a = self.roster[key]
                evidence = {"artifacts": {a["db"]: None, a["receipt"]: None},
                            "verified_count": None, "receipt_snapshot": None,
                            "summary": None, "inventory_error": type(exc).__name__+": "+str(exc)}
        self._record(key, state, reason, evidence, root)

    def report(self):
        if self.journal.poisoned:
            raise IntegrityError("Register halted; reconciliation required")
        counts = Counter(entry["state"] for entry in self.entries.values())
        total = len(self.roster)
        accounted = sum(counts[x] for x in TERMINAL)
        return {"study_id": self.plan["study_id"], "purpose": self.plan["purpose"],
                "plan_sha256": digest(self.plan), "register_head": self.journal.head,
                "register_events": self.journal.count, "planned_runs": total,
                "interactions_planned": self.plan["interactions_planned"],
                "counts": {state: counts[state] for state in STATES},
                "terminally_accounted": accounted, "all_accounted": accounted == total,
                "all_completed": counts["completed"] == total,
                "verified_completed_interactions": sum(
                    self.roster[key]["target"] for key, entry in self.entries.items()
                    if entry["state"] == "completed"),
                "unverified_interactions": None if counts["failed"] or counts["incomplete"]
                    or counts["started"] else 0,
                "runs": [{**a, **self.entries[a["run_id"]]} for a in self.plan["assignments"]]}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.journal.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    plan_parser = sub.add_parser("plan", help="Export design only; no runs")
    plan_parser.add_argument("--study-id", required=True)
    plan_parser.add_argument("--approval-reference")
    for command in ("init", "status", "start", "finish"):
        p = sub.add_parser(command)
        p.add_argument("--plan", type=Path, required=True)
        p.add_argument("--db", type=Path, required=True)
        p.add_argument("--receipt", type=Path, required=True)
        if command in ("start", "finish"):
            p.add_argument("--run-id", required=True)
        if command == "start":
            p.add_argument("--artifacts", type=Path, required=True)
        if command == "finish":
            p.add_argument("--state", choices=TERMINAL, required=True)
            p.add_argument("--reason")
            p.add_argument("--artifacts", type=Path)
    args = parser.parse_args()
    if args.command == "plan":
        print(json.dumps(make_plan(args.study_id, args.approval_reference), indent=2))
        return
    plan = json.loads(args.plan.read_text())
    with StudyRegister(args.db, args.receipt, plan, create=args.command == "init") as register:
        if args.command == "start":
            register.start(args.run_id, args.artifacts)
        elif args.command == "finish":
            register.finish(args.run_id, args.state, args.artifacts, args.reason)
        print(json.dumps(register.report(), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
