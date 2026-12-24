"""Only sensor/motor alphabets and committed experience enter the learner."""
from collections import Counter, deque
from math import isfinite, log
from random import Random
from statistics import mean

POLICIES = ("random", "least-visited-shared", "prediction-error", "learning-progress")


class Learner:
    def __init__(self, observations, actions, seed, policy, m=8, epsilon=0.1):
        if (type(m) is not int or m < 2 or not isfinite(epsilon)
                or not 0 <= epsilon <= 1 or policy not in POLICIES):
            raise ValueError("Invalid policy configuration")
        self.observations = tuple(observations)
        self.actions = tuple(actions)
        if (not self.observations or not self.actions
                or len(set(self.observations)) != len(self.observations)
                or len(set(self.actions)) != len(self.actions)):
            raise ValueError("Invalid alphabets")
        self.m, self.epsilon, self.policy = m, epsilon, policy
        self.rng = Random(seed)
        self.counts = {}
        self.history = {}

    def count(self, o, a):
        return sum(self.counts.get((o, a), {}).values())

    def distribution(self, o, a):
        if o not in self.observations or a not in self.actions:
            raise ValueError("Invalid context")
        counts = self.counts.get((o, a), {})
        denominator = sum(counts.values()) + len(self.observations)
        return {s: (counts.get(s, 0) + 1) / denominator for s in self.observations}

    def scores(self, o, a):
        values = list(self.history.get((o, a), ()))
        if len(values) < 2 * self.m:
            return None
        old, recent = mean(values[:self.m]), mean(values[self.m:])
        delta = old - recent
        return {"old": old, "recent": recent, "delta": delta, "lp": max(0., delta)}

    def choose(self, o):
        if o not in self.observations:
            raise ValueError("Unknown observation")
        def least(actions):
            minimum = min(self.count(o, a) for a in actions)
            return self.rng.choice([a for a in actions if self.count(o, a) == minimum])
        if self.policy == "random":
            return self.rng.choice(self.actions), "random"
        if self.rng.random() < self.epsilon:
            return self.rng.choice(self.actions), "epsilon"
        cold = [a for a in self.actions if self.count(o, a) < 2 * self.m]
        if cold:
            return least(cold), "warm-up"
        if self.policy == "least-visited-shared":
            return least(self.actions), "least-visited"
        field = "recent" if self.policy == "prediction-error" else "lp"
        scores = {a: self.scores(o, a)[field] for a in self.actions}
        maximum = max(scores.values())
        if field == "lp" and maximum <= 0:
            return least(self.actions), "fallback"
        return self.rng.choice([a for a in self.actions if scores[a] == maximum]), (
            "surprise" if field == "recent" else "progress")

    def commit(self, o, a, outcome, probability, loss):
        # Validate before any mutation; callers persist the event first.
        expected = self.distribution(o, a).get(outcome)
        if expected is None or probability != expected or loss != -log(expected):
            raise ValueError("Invalid prequential probability/loss")
        self.counts.setdefault((o, a), Counter())[outcome] += 1
        self.history.setdefault((o, a), deque(maxlen=2*self.m)).append(loss)
