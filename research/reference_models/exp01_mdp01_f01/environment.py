"""Controller-only fixed synthetic data. No dispatcher or action-dependent outcomes."""

from .sources import require

OBSERVATIONS = ("plain", "marked", "textured")
ACTIONS = ("observe", "explore", "switch")
EIGHT = (
    ("plain", "plain"),
    ("plain", "marked"),
    ("marked", "marked"),
    ("marked", "plain"),
    ("plain", "plain"),
    ("plain", "plain"),
    ("plain", "marked"),
    ("marked", "marked"),
)
BOUNDARY = (("plain", "plain"),) * 32


def observation(value):
    require(type(value) is str and value in OBSERVATIONS, "invalid public observation")


def action(value):
    require(type(value) is str and value in ACTIONS, "action gate rejected proposal")


class FixedEnvironment:
    def __init__(self, vector):
        require(vector is EIGHT or vector is BOUNDARY, "fixed vectors only")
        self._vector = vector
        self.dispatched = 0

    def before(self, ordinal):
        require(ordinal == self.dispatched + 1 and ordinal <= len(self._vector),
                "synthetic vector exhausted or out of order")
        return self._vector[ordinal - 1][0]

    def take(self, ordinal, before, chosen):
        action(chosen)
        require(before == self.before(ordinal), "public observation differs from vector")
        self.dispatched += 1
        return self._vector[ordinal - 1][1]
