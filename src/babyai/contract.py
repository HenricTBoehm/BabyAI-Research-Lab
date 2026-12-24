"""Sensor and motor alphabets, not the environment's transition law."""
from enum import IntEnum
from itertools import product

Observation = tuple[int, int, int]  # position, light, contact

class Action(IntEnum):
    LEFT = 0
    RIGHT = 1
    INTERACT = 2
    WAIT = 3

OBSERVATIONS: tuple[Observation, ...] = tuple(product(range(5), range(2), range(2)))
ACTIONS = tuple(Action)
