"""Cooperative synthetic clock and closure contract; no Linux stop authority."""

from dataclasses import dataclass
import time

from .sources import require

SECOND = 1_000_000_000
WORK = 120 * SECOND
CLEANUP = 60 * SECOND
TOTAL = WORK + CLEANUP
EXCHANGE = 5 * SECOND
PROSPECTIVE_ENVIRONMENT = "W0"
AUTOMATIC_RETRIES = NETWORK_ACCESSES = EXTERNAL_ACTIONS = 0


@dataclass(frozen=True)
class StopEvidence:
    stopped: bool
    eof: bool
    reaped: bool
    empty: bool

    def complete(self):
        return all(value is True for value in (self.stopped, self.eof, self.reaped, self.empty))


class SimulatedGroup:
    def stop(self):
        return StopEvidence(True, True, True, True)


class Supervision:
    def __init__(self, clock=time.monotonic_ns):
        self.clock = clock
        self.t0 = self.last = self.clock()
        require(type(self.t0) is int and self.t0 >= 0, "invalid initial monotonic clock")
        self.group = SimulatedGroup()
        self.stopping = False

    def now(self):
        current = self.clock()
        require(type(current) is int and current >= self.last, "nonmonotone clock")
        self.last = current
        return current

    def work(self):
        require(not self.stopping, "work gate closed")
        current = self.now()
        require(current < self.t0 + WORK, "work deadline")
        return current

    def exchange_deadline(self):
        return min(self.work() + EXCHANGE, self.t0 + WORK)

    def check_exchange(self, deadline):
        require(self.work() < deadline, "exchange deadline")

    def begin_stop(self):
        self.stopping = True
        return min(self.now() + CLEANUP, self.t0 + TOTAL)
