from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from babyai.agent import Agent, WorldModel
from babyai.contract import ACTIONS, OBSERVATIONS, Action
from babyai.environment import Environment
from babyai.experiment import run


class ModelTests(unittest.TestCase):
    def test_birth_uniform(self):
        model = WorldModel()
        self.assertEqual(model.pairs_seen, 0)
        self.assertEqual(set(model.distribution(OBSERVATIONS[0], Action.WAIT).values()), {1 / 20})

    def test_update_is_local(self):
        model = WorldModel()
        o, n = OBSERVATIONS[:2]
        model.learn(o, Action.RIGHT, n)
        predictions = model.distribution(o, Action.RIGHT)
        self.assertAlmostEqual(sum(predictions.values()), 1)
        self.assertAlmostEqual(predictions[n], 2 / 21)
        self.assertEqual(model.count(o, Action.LEFT), 0)

    def test_unknown_action_does_not_learn(self):
        model = WorldModel()
        with self.assertRaises(ValueError):
            model.learn(OBSERVATIONS[0], 99, OBSERVATIONS[1])
        self.assertEqual(model.pairs_seen, 0)

    def test_least_visited_explores_all_actions(self):
        agent, o = Agent(42, "least-visited"), OBSERVATIONS[0]
        visited = []
        for _ in ACTIONS:
            a = agent.choose(o)
            visited.append(a)
            agent.model.learn(o, a, o)
        self.assertEqual(set(visited), set(ACTIONS))

    def test_switch_and_boundaries(self):
        env = Environment()
        self.assertEqual(env.step(Action.LEFT), (0, 0, 0))
        self.assertEqual(env.step(Action.INTERACT), (0, 0, 0))
        env.step(Action.RIGHT)
        self.assertEqual(env.step(Action.RIGHT), (2, 0, 1))
        self.assertEqual(env.step(Action.INTERACT), (2, 1, 1))
        self.assertEqual(env.step(Action.INTERACT), (2, 0, 1))

    def test_invalid_motor_command(self):
        with self.assertRaises(ValueError):
            Environment().step(2)


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "run.sqlite"

    def test_zero_steps(self):
        result = run(self.path, seed=4, policy="random", steps=0)
        self.assertEqual(result["observed_pairs"], 0)
        self.assertIsNone(result["overall_mean_log_loss"])

    def test_continuation_equals_uninterrupted_run(self):
        run(self.path, seed=4, policy="least-visited", steps=87)
        resumed = run(self.path, seed=4, policy="least-visited", steps=300)
        second = self.path.with_name("fresh.sqlite")
        fresh = run(second, seed=4, policy="least-visited", steps=300)
        self.assertEqual(resumed, fresh)
        def rows(path):
            with closing(sqlite3.connect(path)) as db:
                return db.execute("SELECT * FROM experience ORDER BY step").fetchall()
        self.assertEqual(rows(self.path), rows(second))

    def test_configuration_mismatch(self):
        run(self.path, seed=4, policy="random", steps=5)
        with self.assertRaisesRegex(ValueError, "configuration mismatch"):
            run(self.path, seed=5, policy="random", steps=6)

    def test_smaller_budget_rejected(self):
        run(self.path, seed=4, policy="random", steps=5)
        with self.assertRaises(ValueError):
            run(self.path, seed=4, policy="random", steps=4)

    def test_inconsistent_history_rejected(self):
        run(self.path, seed=4, policy="random", steps=5)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE experience SET probability=0.9 WHERE step=1")
        with self.assertRaisesRegex(ValueError, "Replay mismatch"):
            run(self.path, seed=4, policy="random", steps=6)

    def test_missing_history_rejected(self):
        run(self.path, seed=4, policy="random", steps=5)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM experience WHERE step=2")
        with self.assertRaisesRegex(ValueError, "sequence"):
            run(self.path, seed=4, policy="random", steps=6)

    def test_prequential_loss_decreases_in_development_fixture(self):
        result = run(self.path, seed=42, policy="least-visited", steps=1000)
        self.assertGreater(result["observed_pairs"], 0)
        self.assertLess(result["last_window_mean_log_loss"], result["first_window_mean_log_loss"])

    def test_failed_persistence_stops_run(self):
        run(self.path, seed=4, policy="random", steps=2)
        with patch("babyai.experiment.ExperienceStore.append", side_effect=sqlite3.OperationalError("injected")) as append:
            with self.assertRaises(sqlite3.OperationalError):
                run(self.path, seed=4, policy="random", steps=5)
            self.assertEqual(append.call_count, 1)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM experience").fetchone()[0], 2)
        result = run(self.path, seed=4, policy="random", steps=5)
        self.assertEqual(result["steps"], 5)

    def test_negative_budget_rejected(self):
        with self.assertRaises(ValueError):
            run(self.path, seed=4, policy="random", steps=-1)


if __name__ == "__main__":
    unittest.main()
