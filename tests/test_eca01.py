import copy
from collections import Counter, deque
from contextlib import closing
import json
import math
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from babyai.eca01.evaluator import evaluate, kernel
from babyai.eca01.experiment import run
from babyai.eca01.fixtures import fixture
from babyai.eca01.journal import Journal, IntegrityError, digest
from babyai.eca01.learner import Learner, POLICIES


def agent(policy="learning-progress", epsilon=0):
    return Learner(((0,), (1,)), (0, 1), 42, policy, 2, epsilon)


class LearningTests(unittest.TestCase):
    def test_birth(self):
        a = agent()
        self.assertEqual(a.distribution((0,), 0), {(0,): .5, (1,): .5})
        self.assertIsNone(a.scores((0,), 0))
        self.assertEqual(a.choose((0,))[1], "warm-up")

    def test_windows(self):
        a = agent()
        a.history[((0,), 0)] = deque([4., 2., 2., 0.], maxlen=4)
        self.assertEqual(a.scores((0,), 0), {"old": 3., "recent": 1., "delta": 2., "lp": 2.})
        a.history[((1,), 1)] = deque([3., 3., 3., 3.], maxlen=4)
        self.assertEqual(a.scores((0,), 0)["lp"], 2.)
        self.assertEqual(a.scores((1,), 1)["lp"], 0.)
        a.history[((0,), 0)].extend([3., 3.])
        self.assertEqual(a.scores((0,), 0)["delta"], -2.)
        self.assertEqual(a.scores((0,), 0)["lp"], 0.)

    def test_distinct_preferences(self):
        for policy, expected in (("prediction-error", (0, "surprise")),
                                 ("learning-progress", (1, "progress"))):
            a = agent(policy)
            for x, losses in enumerate(([3.]*4, [2., 2., 1., 1.])):
                a.counts[((0,), x)] = Counter({(0,): 4})
                a.history[((0,), x)] = deque(losses, maxlen=4)
            self.assertEqual(a.choose((0,)), expected)

    def test_validation(self):
        for m, e in ((1, .1), (2, math.nan), (2, 1.1)):
            with self.assertRaises(ValueError):
                Learner(((0,),), (0,), 0, "random", m, e)
        a = agent()
        with self.assertRaises(ValueError):
            a.commit((0,), 0, (1,), .7, 0)
        self.assertEqual(a.count((0,), 0), 0)

    def test_seed_and_epsilon(self):
        a, b = agent(epsilon=1), agent(epsilon=1)
        seq = [a.choose((0,)) for _ in range(40)]
        self.assertEqual(seq, [b.choose((0,)) for _ in range(40)])
        self.assertEqual(set(seq), {(0, "epsilon"), (1, "epsilon")})

    def test_warmup_balances_local_visits(self):
        a = agent()
        for _ in range(8):
            action, reason = a.choose((0,))
            self.assertEqual(reason, "warm-up")
            p = a.distribution((0,), action)[(1,)]
            a.commit((0,), action, (1,), p, -math.log(p))
        self.assertEqual([a.count((0,), x) for x in a.actions], [4, 4])
        self.assertEqual(a.choose((0,))[1], "progress")

    def test_prequential_and_fallback(self):
        a = agent()
        for x in a.actions:
            for outcome in ((0,), (1,), (0,), (1,)):
                p = a.distribution((0,), x)[outcome]
                a.commit((0,), x, outcome, p, -math.log(p))
        self.assertEqual(a.count((0,), 0), 4)
        # Arithmetic fixture for equal stationary losses.
        for x in a.actions:
            a.history[((0,), x)] = deque([1.]*4, maxlen=4)
        self.assertEqual(a.choose((0,))[1], "fallback")

    def test_oracle_and_parity(self):
        q = kernel("E1")
        self.assertEqual(len(q), 4)
        for o, action in q:
            self.assertEqual(sum(q[o, action].values()), 1)
            for seed in range(8):
                env = fixture("E1", seed)
                env.state = o
                self.assertIn(env.step(action), q[o, action])
        for o, action in kernel("E0"):
            env = fixture("E0", 0)
            env.env._position, env.env._light = o[:2]
            self.assertEqual(kernel("E0")[o, action], {env.step(action): 1.})
        self.assertEqual(len(kernel("E0")), 40)

    def test_evaluation_read_only(self):
        for policy in POLICIES:
            a = agent(policy)
            before = copy.deepcopy(a.__dict__)
            score = evaluate("E1", a)
            self.assertAlmostEqual(score["entropy"], math.log(2)/2)
            self.assertAlmostEqual(score["excess"], math.log(2)/2)
            self.assertEqual(score["coverage"], 0)
            self.assertEqual(a.rng.getstate(), before["rng"].getstate())
            self.assertEqual(a.counts, before["counts"])
            self.assertEqual(a.history, before["history"])


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def paths(self, name):
        return self.root / (name+".db"), self.root / (name+".json")

    def invoke(self, run_id, target, **kwargs):
        config = dict(name="E1", policy="learning-progress", environment_seed=17,
                      policy_seed=19, m=2, epsilon=.1)
        config.update(kwargs)
        return run(*self.paths(run_id), target=target, **config)

    def test_split_replay(self):
        full = self.invoke("full", 105)
        self.invoke("split", 13)
        split = self.invoke("split", 105)
        self.assertEqual(full, split)
        self.assertIn(100, split["checkpoints"])

    def test_all_arms_and_fixtures_technical_smoke(self):
        for name in ("E0", "E1"):
            for policy in POLICIES:
                result = self.invoke(name+policy, 8, name=name, policy=policy)
                self.assertEqual(result["count"], 8)
                self.assertEqual(sum(result["action_counts"].values()), 8)
                self.assertEqual(result["disposition"], "target-reached")

    def test_replay_rejects_rehashed_invalid_event(self):
        self.invoke("run", 2)
        db, receipt = self.paths("run")
        with closing(sqlite3.connect(db)) as conn, conn:
            manifest, _, _ = conn.execute("SELECT manifest,count,head FROM meta").fetchone()
            head = digest(json.loads(manifest))
            for step, payload, _ in conn.execute("SELECT step,payload,head FROM events ORDER BY step").fetchall():
                event = json.loads(payload)
                event["reason"] = "invented"
                head = digest([head, step, event])
                conn.execute("UPDATE events SET payload=?, head=? WHERE step=?", (json.dumps(event), head, step))
            conn.execute("UPDATE meta SET head=?", (head,))
        saved = json.loads(receipt.read_text())
        saved["head"] = head
        receipt.write_text(json.dumps(saved))
        with self.assertRaisesRegex(IntegrityError, "Replay diverged"):
            self.invoke("run", 3)

    def test_tail_truncation(self):
        self.invoke("run", 5)
        db, receipt = self.paths("run")
        with closing(sqlite3.connect(db)) as conn, conn:
            conn.execute("DELETE FROM events WHERE step=5")
        with self.assertRaises(IntegrityError):
            self.invoke("run", 6)

    def test_coordinated_internal_truncation(self):
        self.invoke("run", 5)
        db, receipt = self.paths("run")
        with closing(sqlite3.connect(db)) as conn, conn:
            head = conn.execute("SELECT head FROM events WHERE step=4").fetchone()[0]
            conn.execute("DELETE FROM events WHERE step=5")
            conn.execute("UPDATE meta SET count=4, head=?", (head,))
        with self.assertRaises(IntegrityError):
            self.invoke("run", 6)

    def test_gap_and_mutation(self):
        for name, sql in (("gap", "DELETE FROM events WHERE step=2"),
                          ("mutation", "UPDATE events SET payload='{}' WHERE step=2")):
            self.invoke(name, 5)
            with closing(sqlite3.connect(self.paths(name)[0])) as conn, conn:
                conn.execute(sql)
            with self.assertRaises(IntegrityError):
                self.invoke(name, 6)

    def test_config_and_missing_receipt(self):
        self.invoke("run", 5)
        with self.assertRaises(IntegrityError):
            self.invoke("run", 6, policy_seed=3)
        self.paths("run")[1].unlink()
        with self.assertRaises(IntegrityError):
            self.invoke("run", 6)

    def test_transaction_failure_before_commit(self):
        db, receipt = self.paths("run")
        with Journal(db, receipt, {"id": 0}) as j:
            j.connection.execute("CREATE TRIGGER stop BEFORE INSERT ON events BEGIN SELECT RAISE(ABORT, 'stop'); END")
            with self.assertRaises(sqlite3.DatabaseError):
                j.append({"hello": 1})
            self.assertTrue(j.poisoned)
            with self.assertRaises(IntegrityError):
                j.append({"hello": 1})
        with Journal(db, receipt, {"id": 0}) as j:
            self.assertEqual(j.count, 0)

    def test_failure_after_commit_before_receipt(self):
        db, receipt = self.paths("run")
        with Journal(db, receipt, {"id": 0}) as j:
            with patch("babyai.eca01.journal.write_receipt", side_effect=OSError("stop")):
                with self.assertRaises(OSError):
                    j.append({"hello": 1})
            self.assertTrue(j.poisoned)
            self.assertEqual(j._meta()[1], 1)
            self.assertEqual(json.loads(receipt.read_text())["count"], 0)
        with self.assertRaises(IntegrityError):
            Journal(db, receipt, {"id": 0})

    def test_commit_before_learning(self):
        original = Learner.commit
        db, receipt = self.paths("run")
        def checked(self, *args):
            with closing(sqlite3.connect(db)) as conn:
                self_count = conn.execute("SELECT count FROM meta").fetchone()[0]
            assert self_count > sum(sum(c.values()) for c in self.counts.values())
            assert json.loads(receipt.read_text())["count"] == self_count
            return original(self, *args)
        with patch.object(Learner, "commit", checked):
            self.invoke("run", 3)

    def test_single_writer(self):
        db, receipt = self.paths("run")
        with Journal(db, receipt, {"id": 0}):
            with self.assertRaises(BlockingIOError):
                Journal(db, receipt, {"id": 0})


if __name__ == "__main__":
    unittest.main()
