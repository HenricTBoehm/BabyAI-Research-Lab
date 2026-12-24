"""Bounded development run. No comparative pilot runner."""
from collections import Counter
import hashlib
from math import log, fsum
from pathlib import Path
import platform
from . import VERSION
from .evaluator import evaluate, ORACLE_VERSION
from .fixtures import fixture, VERSIONS
from .journal import Journal, IntegrityError, canonical
from .learner import Learner

CHECKPOINTS = (0, 100, 250, 500, 1000, 2000)
LIMIT = 2000


def manifest(name, policy, environment_seed, policy_seed, m=8, epsilon=.1):
    root = Path(__file__).parent
    sources = sorted(root.glob("*.py")) + [root.parent / p for p in ("contract.py", "environment.py")]
    return {"version": VERSION, "fixture": name, "simulator": VERSIONS[name],
            "oracle": ORACLE_VERSION, "policy": policy, "environment_seed": environment_seed,
            "policy_seed": policy_seed, "m": m, "epsilon": epsilon,
            "limit": LIMIT, "checkpoints": CHECKPOINTS,
            "python": platform.python_implementation()+" "+platform.python_version(),
            "sources": {str(p.relative_to(root.parent)): hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in sources}}


def run(db, receipt, *, name, policy, environment_seed, policy_seed,
        target, m=8, epsilon=.1):
    if type(target) is not int or not 0 <= target <= LIMIT:
        raise ValueError("Target must be a total step count in 0..2000")
    env = fixture(name, environment_seed)
    learner = Learner(env.observations, env.actions, policy_seed, policy, m, epsilon)
    config = manifest(name, policy, environment_seed, policy_seed, m, epsilon)
    checkpoints = {0: evaluate(name, learner)}

    def propose():
        o = env.observe()
        a, reason = learner.choose(o)
        scores = [{"action": b, "visits": learner.count(o, b),
                   "scores": learner.scores(o, b)} for b in learner.actions]
        probabilities = learner.distribution(o, a)
        outcome = env.step(a)
        probability = probabilities[outcome]
        return {"observation": o, "action": a, "outcome": outcome,
                "reason": reason, "scores": scores, "probability": probability,
                "loss": -log(probability)}

    def learn(event, step):
        learner.commit(tuple(event["observation"]), event["action"],
                       tuple(event["outcome"]), event["probability"], event["loss"])
        if step in CHECKPOINTS:
            checkpoints[step] = evaluate(name, learner)

    with Journal(db, receipt, config) as journal:
        if target < journal.count:
            raise ValueError("Target precedes durable journal; no truncation")
        for step, saved in enumerate(journal.events, 1):
            if canonical(propose()) != canonical(saved):
                raise IntegrityError(f"Replay diverged at step {step}")
            learn(saved, step)
        while journal.count < target:
            event = propose()
            journal.append(event)
            learn(event, journal.count)
        losses = [event["loss"] for event in journal.events]
        actions = Counter(event["action"] for event in journal.events)
        reasons = Counter(event["reason"] for event in journal.events)
        # In E1 every step offers both alternatives; E0 action counts are descriptive.
        return {"manifest": config, "count": journal.count, "head": journal.head,
                "disposition": "target-reached", "checkpoints": checkpoints,
                "final": evaluate(name, learner),
                "mean_prequential_loss": fsum(losses)/len(losses) if losses else None,
                "action_counts": dict(actions), "reason_counts": dict(reasons),
                "opportunities_per_action": journal.count,
                "excess_auc": (sum((b-a)*(checkpoints[a]["excess"]+checkpoints[b]["excess"])/2
                                   for a,b in zip(CHECKPOINTS, CHECKPOINTS[1:]))
                               if target == LIMIT else None)}
