"""Online learner. Receives only observations and its own actions."""
from collections import Counter, defaultdict
from random import Random

from .contract import ACTIONS, OBSERVATIONS, Action, Observation

POLICIES = ("random", "least-visited")

class WorldModel:
    """Categorical transition estimate with symmetric unit pseudocounts.

    No learned counts at birth; the finite sensor alphabet is an explicit prior.
    This is a one-step observation model, not a causal or latent-state model.
    """
    def __init__(self) -> None:
        self._counts: dict[tuple[Observation, Action], Counter[Observation]] = defaultdict(Counter)

    def count(self, observation: Observation, action: Action) -> int:
        return sum(self._counts.get((observation, action), {}).values())

    def distribution(self, observation: Observation, action: Action) -> dict[Observation, float]:
        counts = self._counts.get((observation, action), {})
        denominator = sum(counts.values()) + len(OBSERVATIONS)
        return {outcome: (counts.get(outcome, 0) + 1) / denominator for outcome in OBSERVATIONS}

    def learn(self, observation: Observation, action: Action, outcome: Observation) -> None:
        if observation not in OBSERVATIONS or outcome not in OBSERVATIONS or not isinstance(action, Action):
            raise ValueError("Invalid experience")
        self._counts[(observation, action)][outcome] += 1

    @property
    def pairs_seen(self) -> int:
        return len(self._counts)


class Agent:
    def __init__(self, seed: int, policy: str) -> None:
        if policy not in POLICIES:
            raise ValueError("Unknown exploration policy")
        self.model = WorldModel()
        self._rng = Random(seed)
        self.policy = policy

    def choose(self, observation: Observation) -> Action:
        if self.policy == "random":
            return self._rng.choice(ACTIONS)
        minimum = min(self.model.count(observation, a) for a in ACTIONS)
        return self._rng.choice([a for a in ACTIONS if self.model.count(observation, a) == minimum])
