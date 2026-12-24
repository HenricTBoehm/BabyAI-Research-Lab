"""Bounded development runs; rebuild learner and simulator by verified replay."""
import math
from pathlib import Path
import platform
from statistics import mean

from . import __version__
from .agent import Agent
from .environment import Environment, ENVIRONMENT_VERSION
from .experience import Experience, ExperienceStore

MAX_STEPS = 100_000

def _mean_loss(records: list[Experience]) -> float | None:
    return mean(-math.log(e.probability) for e in records) if records else None

def run(path: Path, *, seed: int, policy: str, steps: int) -> dict:
    if type(seed) is not int or type(steps) is not int or not 0 <= steps <= MAX_STEPS:
        raise ValueError("Invalid seed or step budget")
    configuration = {
        "schema": 1, "implementation": __version__, "environment": ENVIRONMENT_VERSION,
        "seed": seed, "policy": policy, "python": platform.python_version(),
    }
    agent, env = Agent(seed, policy), Environment()
    with ExperienceStore(path, configuration) as store:
        records = store.records()
        if steps < len(records):
            raise ValueError("Requested total is below the persisted experience count")
        for prior in records:
            observed = env.observe()
            action = agent.choose(observed)
            prediction = agent.model.distribution(observed, action)
            outcome = env.step(action)
            if (prior.observation, prior.action, prior.outcome, prior.probability) != (
                observed, action, outcome, prediction[outcome]
            ):
                raise ValueError(f"Replay mismatch at step {prior.step}; stopped")
            agent.model.learn(observed, action, outcome)
        for step in range(len(records) + 1, steps + 1):
            observed = env.observe()
            action = agent.choose(observed)
            prediction = agent.model.distribution(observed, action)  # before seeing outcome
            outcome = env.step(action)
            experience = Experience(step, observed, action, outcome, prediction[outcome])
            store.append(experience)  # on failure, abort; never acknowledge learning
            agent.model.learn(observed, action, outcome)
            records.append(experience)
    window = min(100, len(records) // 2)
    return {
        "configuration": configuration, "steps": len(records), "observed_pairs": agent.model.pairs_seen,
        "window_size": window,
        "first_window_mean_log_loss": _mean_loss(records[:window]),
        "last_window_mean_log_loss": _mean_loss(records[-window:]) if window else None,
        "overall_mean_log_loss": _mean_loss(records),
    }
