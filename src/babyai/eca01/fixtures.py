"""Offline fixtures; the learner receives only declared alphabets."""
from random import Random
from ..contract import ACTIONS, OBSERVATIONS, Action
from ..environment import Environment

VERSIONS = {"E0": "line-switch-v1", "E1": "two-channel-v1"}


class Line:
    observations = OBSERVATIONS
    actions = tuple(int(a) for a in ACTIONS)

    def __init__(self, seed):
        self.env = Environment()

    def observe(self):
        return self.env.observe()

    def step(self, action):
        return self.env.step(Action(action))


class TwoChannel:
    observations = ((0,), (1,))
    actions = (0, 1)

    def __init__(self, seed):
        self.rng = Random(seed)
        self.state = (0,)

    def observe(self):
        return self.state

    def step(self, action):
        if action not in self.actions:
            raise ValueError("Invalid action")
        # Action 0 flips the bit; action 1 returns a fresh fair bit.
        self.state = (1-self.state[0],) if action == 0 else (self.rng.randrange(2),)
        return self.state


def fixture(name, seed):
    return {"E0": Line, "E1": TwoChannel}[name](seed)
