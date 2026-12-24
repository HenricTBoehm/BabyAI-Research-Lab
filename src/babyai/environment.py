"""Deterministic synthetic environment. No network or external actuators."""
from .contract import Action, Observation

ENVIRONMENT_VERSION = "line-switch-v1"

class Environment:
    def __init__(self) -> None:
        self._position = 0
        self._light = 0
        self._switch = 2

    def observe(self) -> Observation:
        return self._position, self._light, int(self._position == self._switch)

    def step(self, action: Action) -> Observation:
        if not isinstance(action, Action):
            raise ValueError("Invalid motor command")
        if action == Action.LEFT:
            self._position = max(0, self._position - 1)
        elif action == Action.RIGHT:
            self._position = min(4, self._position + 1)
        elif action == Action.INTERACT and self._position == self._switch:
            self._light ^= 1
        return self.observe()
