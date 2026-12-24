from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from babyai.eca01.experiment import run
from babyai.eca01.journal import IntegrityError, digest
from babyai.eca01_registry import StudyRegister, make_plan, assignments, TERMINAL


class RegisterTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.artifacts = self.root / "artifacts"
        self.artifacts.mkdir()
        self.db = self.root / "registry.sqlite"
        self.receipt = self.root / "registry.json"
        self.plan = make_plan("T13-test", technical=True)
        self.roster = self.plan["assignments"]

    def register(self, create=False, plan=None):
        return StudyRegister(self.db, self.receipt, plan or self.plan, create=create)

    def perform(self, assignment, target=None, **changes):
        a = assignment
        config = dict(name=a["fixture"], policy=a["policy"],
                      environment_seed=a["environment_seed"], policy_seed=a["policy_seed"],
                      target=a["target"] if target is None else target)
        config.update(changes)
        return run(self.artifacts/a["db"], self.artifacts/a["receipt"], **config)

    def test_pilot_design_and_pairing(self):
        p = make_plan("ECA01-pilot")
        roster = p["assignments"]
        self.assertEqual(len(roster), 160)
        self.assertEqual(p["interactions_planned"], 320000)
        self.assertEqual(len({a["run_id"] for a in roster}), 160)
        self.assertEqual(len({a["db"] for a in roster}), 160)
        for rep in range(20):
            for fixture in ("E0", "E1"):
                group = [a for a in roster if a["replicate"] == rep and a["fixture"] == fixture]
                self.assertEqual(len(group), 4)
                self.assertEqual(len({a["environment_seed"] for a in group}), 1)
                self.assertEqual(len({a["policy_seed"] for a in group}), 1)
                self.assertNotEqual(group[0]["environment_seed"], group[0]["policy_seed"])
        self.assertEqual(p, make_plan("ECA01-pilot"))
        self.assertFalse(set(a["run_id"] for a in roster) &
                         set(a["run_id"] for a in assignments("other")))

    def test_checked_in_candidate_roster(self):
        path = Path(__file__).resolve().parents[1] / "research/ECA-01-T13-Assignment-Roster.csv"
        with path.open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        expected = [{**{k: str(v) for k,v in a.items()}, "initial_state": "planned"}
                    for a in assignments("ECA01-pilot-candidate")]
        self.assertEqual(rows, expected)

    def test_all_planned_visible_and_no_approval(self):
        plan = make_plan("ECA01-pilot")
        with self.register(True, plan) as r:
            report = r.report()
            self.assertEqual(report["counts"]["planned"], 160)
            self.assertFalse(report["all_accounted"])
            self.assertFalse(report["all_completed"])
            with self.assertRaisesRegex(IntegrityError, "authorization"):
                r.start(plan["assignments"][0]["run_id"], self.artifacts)
            self.assertEqual(r.report()["register_events"], 0)

    def test_terminal_accounting_all_outcomes(self):
        with self.register(True) as r:
            completed, failed, incomplete, unstarted, *rest = self.roster
            for a in (completed, failed, incomplete):
                r.start(a["run_id"], self.artifacts)
            expected = self.perform(completed)
            r.finish(completed["run_id"], "completed", self.artifacts)
            r.finish(failed["run_id"], "failed", self.artifacts, "injected exception")
            self.perform(incomplete, 3)
            r.finish(incomplete["run_id"], "incomplete", self.artifacts, "stopped early")
            for a in [unstarted, *rest]:
                r.finish(a["run_id"], "not-run", reason="development stop")
            report = r.report()
            self.assertEqual(report["terminally_accounted"], 8)
            self.assertTrue(report["all_accounted"])
            self.assertFalse(report["all_completed"])
            self.assertEqual(report["counts"], dict(planned=0, started=0, completed=1,
                                                     failed=1, incomplete=1, **{"not-run":5}))
            self.assertEqual(report["verified_completed_interactions"], 8)
            self.assertIsNone(report["unverified_interactions"])
            self.assertEqual(report["runs"][0]["evidence"]["summary"]["head"], expected["head"])
            self.assertIsNone(report["runs"][1]["evidence"]["summary"])
            self.assertIsNone(report["runs"][2]["evidence"]["verified_count"])
        with self.register() as r:
            self.assertEqual(r.report(), report)

    def test_no_retry_unassigned_or_terminal_rewrite(self):
        a = self.roster[0]["run_id"]
        with self.register(True) as r:
            with self.assertRaises(IntegrityError):
                r.start("unassigned", self.artifacts)
            with self.assertRaises(IntegrityError):
                r.finish(a, "completed", self.artifacts)
            r.start(a, self.artifacts)
            with self.assertRaises(IntegrityError):
                r.start(a, self.artifacts)
            with self.assertRaises(IntegrityError):
                r.finish(a, "failed", self.artifacts, "")
            r.finish(a, "failed", self.artifacts, "failed")
            for state in TERMINAL:
                with self.assertRaises(IntegrityError):
                    r.finish(a, state, reason="retry")
            with self.assertRaises(IntegrityError):
                r.start(a, self.artifacts)

    def test_interrupted_started_remains_visible(self):
        with self.register(True) as r:
            r.start(self.roster[0]["run_id"], self.artifacts)
        with self.register() as r:
            self.assertEqual(r.report()["counts"]["started"], 1)
            self.assertFalse(r.report()["all_accounted"])
            self.assertIsNone(r.report()["unverified_interactions"])

    def test_partial_or_wrong_config_cannot_complete(self):
        for a, params in zip(self.roster[:2], [{"target": 3}, {"policy_seed": 1}]):
            with self.register(create=a == self.roster[0]) as r:
                r.start(a["run_id"], self.artifacts)
                self.perform(a, **params)
                with self.assertRaises(IntegrityError):
                    r.finish(a["run_id"], "completed", self.artifacts)
                self.assertEqual(r.entries[a["run_id"]]["state"], "started")

    def test_receipt_mismatch_cannot_complete(self):
        a = self.roster[0]
        with self.register(True) as r:
            r.start(a["run_id"], self.artifacts)
            self.perform(a)
            (self.artifacts/a["receipt"]).write_text("{}")
            with self.assertRaises(IntegrityError):
                r.finish(a["run_id"], "completed", self.artifacts)

    def test_readonly_completion_preserves_artifacts(self):
        a = self.roster[0]
        with self.register(True) as r:
            r.start(a["run_id"], self.artifacts)
            self.perform(a)
            paths = [self.artifacts/a[x] for x in ("db", "receipt")]
            before = [p.read_bytes() for p in paths]
            r.finish(a["run_id"], "completed", self.artifacts)
            self.assertEqual([p.read_bytes() for p in paths], before)

    def test_reject_preexisting_run_and_root_switch(self):
        a, b = self.roster[:2]
        with self.register(True) as r:
            self.perform(a)
            with self.assertRaises(IntegrityError):
                r.start(a["run_id"], self.artifacts)
            r.start(b["run_id"], self.artifacts)
            with self.assertRaises(IntegrityError):
                r.finish(b["run_id"], "incomplete", self.root, "wrong root")

    def test_plan_and_register_tamper(self):
        with self.register(True) as r:
            r.start(self.roster[0]["run_id"], self.artifacts)
        changed = json.loads(json.dumps(self.plan))
        changed["assignments"].pop()
        with self.assertRaises(IntegrityError):
            self.register(plan=changed)
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("DELETE FROM events")
        with self.assertRaises(IntegrityError):
            self.register()

    def test_unavailable_artifact_storage_is_explicit(self):
        a = self.roster[0]
        with self.register(True) as r:
            r.start(a["run_id"], self.artifacts)
            for path in self.artifacts.iterdir():
                path.unlink()
            self.artifacts.rmdir()
            r.finish(a["run_id"], "failed", self.artifacts, "storage inaccessible")
            e = r.entries[a["run_id"]]["evidence"]
            self.assertIsNotNone(e["inventory_error"])
            self.assertIsNone(e["verified_count"])
            self.assertIsNone(e["summary"])

    def test_postcommit_failure_no_silent_terminal(self):
        a = self.roster[0]["run_id"]
        with self.register(True) as r:
            r.start(a, self.artifacts)
            with patch("babyai.eca01.journal.write_receipt", side_effect=OSError("test")):
                with self.assertRaises(OSError):
                    r.finish(a, "failed", self.artifacts, "injected")
            self.assertEqual(r.entries[a]["state"], "started")
            with self.assertRaises(IntegrityError):
                r.report()
        with self.assertRaises(IntegrityError):
            self.register()

    def test_missing_register_not_recreated(self):
        with self.assertRaises(IntegrityError):
            self.register()
        self.assertFalse(self.db.exists())
        with self.register(True):
            pass
        self.receipt.unlink()
        with self.assertRaises(IntegrityError):
            self.register()
