"""EXP-W0 candidate: deterministic finite graph. No execution entrypoint."""
from dataclasses import dataclass
from enum import StrEnum

FIXTURE_ID = "EXP-W0-v0.1.0-CANDIDATE"

class Action(StrEnum):
    OBSERVE = "observe"
    EXPLORE = "explore"
    SWITCH = "switch"

# Controller-private specification, not learner input. This is not a security
# boundary: future isolation must put the learner outside this module/process.
_OBSERVATIONS = ("plain", "marked", "plain", "textured", "marked", "plain")
# EXPLORE follows a ring; SWITCH crosses to a different region.
_EXPLORE = (1, 2, 3, 4, 5, 0)
_SWITCH = (3, 4, 0, 5, 1, 2)
_ALPHABET = frozenset(_OBSERVATIONS)
_INITIAL_STATE = 0

@dataclass(frozen=True, slots=True)
class ObservationFrame:
    """Only these data may cross the future learner boundary."""
    observation: str
    available_actions: tuple[str, ...]

    def __post_init__(self):
        if type(self.observation) is not str or self.observation not in _ALPHABET:
            raise ValueError("outside observation alphabet")
        if (type(self.available_actions) is not tuple
                or any(type(a) is not str for a in self.available_actions)
                or self.available_actions != tuple(a.value for a in Action)):
            raise ValueError("outside approved action alphabet")

def validate_fixture() -> dict:
    """Structural check only: does not initialize a world or traverse a run."""
    if not (len(_OBSERVATIONS) == len(_EXPLORE) == len(_SWITCH) == 6
            and len(_ALPHABET) == 3 and 0 <= _INITIAL_STATE < 6
            and all(type(v) is int for v in _EXPLORE)
            and set(_EXPLORE) == set(range(6))
            and all(type(v) is int and 0 <= v < 6 for v in _SWITCH)
            and all(_SWITCH[i] != i for i in range(6))
            and len(set(_SWITCH)) == 6):
        raise ValueError("invalid static fixture specification")
    # Graph reachability calculation over specification, not interactions.
    reachable = {_INITIAL_STATE}
    for _ in range(6):
        reachable |= {_EXPLORE[i] for i in reachable} | {_SWITCH[i] for i in reachable}
    if reachable != set(range(6)):
        raise ValueError("unreachable location in fixture specification")
    return {"fixture": FIXTURE_ID, "locations": 6, "observation_symbols": 3,
            "actions": len(Action), "all_locations_structurally_reachable": True,
            "deterministic": True, "scope": "STATIC DESIGN ONLY"}

def _transition_spec(state: int, action: str) -> tuple[int, ObservationFrame]:
    """Pure mathematical candidate kernel; not called by G01 tests or CLI."""
    if type(state) is not int or not 0 <= state < 6:
        raise ValueError("invalid private state")
    if type(action) is not str:
        raise ValueError("invalid action type")
    a = Action(action)
    nxt = state if a is Action.OBSERVE else (
        _EXPLORE[state] if a is Action.EXPLORE else _SWITCH[state])
    return nxt, ObservationFrame(_OBSERVATIONS[nxt], tuple(x.value for x in Action))
