"""Deterministic clock and independent manager/kernel model. No host operations."""

from dataclasses import asdict, dataclass
from hashlib import sha256

from .contract import Birth, Closure, Denied, Exit, Population, Process, Stop
from .ledger import digest
from .state import sha256_text


class SyntheticClock:
    def __init__(self, now: int):
        self.time = now
        self.events = []

    def now(self) -> int:
        return self.time

    def schedule(self, at, callback):
        if at < self.time:
            raise ValueError("cannot schedule in the past")
        self.events.append((at, callback))
        self.events.sort(key=lambda event: event[0])

    def advance(self, to: int):
        if to < self.time:
            raise ValueError("clock cannot go backwards")
        while self.events and self.events[0][0] <= to:
            self.time, callback = self.events.pop(0)
            callback()
        self.time = to


@dataclass
class ProcessState:
    identity: Process
    exited: bool = False
    reaped: bool = False
    wait_status: int | None = None
    reaper_ref: str | None = None


class SyntheticKernel:
    """Processes, streams and recursive population change independently of STOP."""

    def __init__(self):
        self.domain = None
        self.retained = False
        self.processes = []
        self.streams = {}
        self.population_available = True

    def try_prune(self):
        if self.retained:
            return False
        self.domain = None
        return True

    def birth(self, member):
        serial = len(self.processes) + 1
        identity = Process(100 + serial, 900 + serial, f"pidfd-{serial}", member)
        self.processes.append(ProcessState(identity))
        return identity

    def exit_all(self):
        for process in self.processes:
            process.exited = True
            process.reaped = True
            process.wait_status = 0
            process.reaper_ref = "synthetic-manager-reaper"
        for stream in self.streams:
            self.streams[stream] = True

    def population(self, group):
        if not self.population_available:
            return None
        return any(
            not process.exited and (
                process.identity.member == group
                or process.identity.member.path.startswith(group.path + "/")
            ) for process in self.processes
        )


class SyntheticPlatform:
    def __init__(self, clock, kernel, permit):
        self.clock = clock
        self.kernel = kernel
        self.permit = permit
        self.armed = None
        self.deadlines = None
        self.binding = None
        self.locked = True
        self.receipt = None
        self.started = 0
        self.released = False
        self.science_ok = True
        self.ack_stop = True
        self.dispatches = []

    def authorized(self, admission):
        return self.permit is not None and admission == self.permit

    def arm(self, domain, deadlines):
        if (self.armed is not None or self.permit is None or domain != self.permit.domain
                or deadlines.t0 != self.permit.t0
                or not deadlines.t0 <= self.clock.now() < deadlines.fallback):
            raise Denied("invalid or duplicate arming")
        self.armed = domain
        self.deadlines = deadlines
        self.binding = digest({"admission": asdict(self.permit), "fallback": deadlines.fallback,
                               "total": deadlines.total})
        self.locked = False
        self.clock.schedule(deadlines.fallback, self._deadline)

    def _deadline(self):
        if not self.released and (self.receipt is None or self.receipt.acknowledged is None):
            self._stop(self.armed, "deadline", self.deadlines.fallback, fallback=True)

    def _binding(self, domain):
        if domain != self.armed or domain != self.kernel.domain or not self.kernel.retained:
            raise Denied("original held object unavailable")

    def _gate(self, domain):
        if (
            self.locked or domain != self.armed or self.released
            or self.clock.now() >= self.deadlines.fallback
        ):
            raise Denied("synthetic start gate closed")

    def stage_held(self, domain):
        self._gate(domain)
        if self.kernel.domain is not None:
            raise Denied("domain already exists")
        self.kernel.domain = domain
        self.kernel.retained = True
        return self.kernel.domain

    def start_once(self, domain, receipt):
        self._gate(domain)
        self._binding(domain)
        if self.started or not self._receipt_matches(receipt):
            raise Denied("missing, mismatched or consumed OPEN receipt")
        self.started += 1
        supervisor = self.kernel.birth(domain.objects[1])
        self.kernel.streams["status-pipe"] = False
        return Birth(domain, supervisor, ("status-pipe",))

    def stop_status(self, domain):
        if domain != self.armed:
            raise Denied("stop status binding mismatch")
        return self.receipt

    def _stop(self, domain, reason, trigger, *, fallback=False):
        if domain != self.armed:
            raise Denied("stop request binding mismatch")
        self.locked = True
        if self.receipt is not None:
            if not fallback and (self.receipt.reason != "normal" or reason == "normal"):
                return self.receipt
            trigger = min(trigger, self.receipt.trigger)
        dispatch = None
        ack = None
        if reason != "normal" and self.kernel.domain == domain and self.kernel.retained:
            dispatch = self.clock.now()
            self.dispatches.append((domain, reason, dispatch))
            ack = dispatch if self.ack_stop else None
        self.receipt = Stop(domain, reason, trigger, True, dispatch, ack)
        return self.receipt

    def stop(self, domain, reason):
        return self._stop(domain, reason, self.clock.now())

    def lose_supervisor(self):
        self.kernel.processes[0].exited = True
        self._stop(self.armed, "supervisor-loss", self.clock.now())

    def observe(self, domain):
        self._binding(domain)
        processes = self.kernel.processes
        populations = tuple(
            Population(group, self.kernel.population(group), group) for group in domain.objects
        )
        return Closure(
            domain, self.kernel.domain, self.clock.now(), self.locked, self.kernel.retained,
            tuple(process.identity for process in processes),
            tuple(Exit(p.identity, p.exited, p.reaped, p.wait_status, p.reaper_ref)
                  for p in processes),
            tuple(self.kernel.streams),
            tuple(stream for stream, eof in self.kernel.streams.items() if eof),
            populations, self.science_ok,
            sha256(b"fixed synthetic science evidence").hexdigest() if self.science_ok else None,
        )

    def _receipt_matches(self, receipt):
        return (receipt is not None and receipt.binding == self.binding
                and sha256_text(receipt.record_sha256))

    def release(self, domain, receipt):
        self._binding(domain)
        if not self.locked or not self._receipt_matches(receipt):
            raise Denied("gate or closure acknowledgement unavailable at retention release")
        self.kernel.retained = False
        self.released = True
