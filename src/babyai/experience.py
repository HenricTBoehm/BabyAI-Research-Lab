"""Single-writer SQLite experience journal. Historical rows are not updated.

This is a local engineering journal, not a tamper-resistant evidence system.
"""
from dataclasses import dataclass
import json
from pathlib import Path
import sqlite3

from .contract import OBSERVATIONS, Action, Observation


@dataclass(frozen=True)
class Experience:
    step: int
    observation: Observation
    action: Action
    outcome: Observation
    probability: float

    def row(self) -> tuple:
        return self.step, json.dumps(self.observation), int(self.action), json.dumps(self.outcome), self.probability


def _observation(text: str) -> Observation:
    values = json.loads(text)
    if not isinstance(values, list) or len(values) != 3 or any(type(v) is not int for v in values):
        raise ValueError("Malformed observation")
    result = tuple(values)
    if result not in OBSERVATIONS:
        raise ValueError("Observation outside sensor alphabet")
    return result


class ExperienceStore:
    def __init__(self, path: Path, configuration: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        existed = path.exists()
        self.db = sqlite3.connect(path)
        try:
            self.db.execute("PRAGMA synchronous=FULL")
            encoded = json.dumps(configuration, sort_keys=True, separators=(",", ":"), allow_nan=False)
            with self.db:
                if not existed:
                    self.db.execute("CREATE TABLE configuration (id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL)")
                    self.db.execute("INSERT INTO configuration VALUES (1, ?)", (encoded,))
                    self.db.execute("""CREATE TABLE experience (
                        step INTEGER PRIMARY KEY CHECK(step >= 1),
                        observation TEXT NOT NULL, action INTEGER NOT NULL CHECK(action BETWEEN 0 AND 3),
                        outcome TEXT NOT NULL, probability REAL NOT NULL CHECK(probability > 0 AND probability <= 1)
                    )""")
                rows = self.db.execute("SELECT id, body FROM configuration").fetchall()
                if rows != [(1, encoded)]:
                    raise ValueError("Run configuration mismatch; use a new database")
        except BaseException:
            self.db.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.db.close()

    def records(self) -> list[Experience]:
        records = []
        for step, observation, action, outcome, probability in self.db.execute(
            "SELECT step, observation, action, outcome, probability FROM experience ORDER BY step"
        ):
            if step != len(records) + 1 or not 0 < probability <= 1:
                raise ValueError("Invalid experience sequence")
            records.append(Experience(step, _observation(observation), Action(action), _observation(outcome), probability))
        return records

    def append(self, experience: Experience) -> None:
        with self.db:
            self.db.execute("INSERT INTO experience VALUES (?, ?, ?, ?, ?)", experience.row())
