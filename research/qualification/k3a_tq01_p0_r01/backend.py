"""P0 platform adapter. No transport, manager extension or launcher is selected here."""

from dataclasses import dataclass
from typing import ContextManager, Protocol

from ..k3a_tq01_p0.backend import Backend
from ..k3a_tq01_p0.contract import (
    Admission, Birth, Closure, ClosureReceipt, Deadlines, Denied, Domain, Exit,
    OpenReceipt, Process, Stop,
)
from ..k3a_tq01_p0.state import sha256_text, valid_admission
from .linux import verify_process
from .systemd import TASK_LIMITS, transient, validate_domain


INACTIVE = "R01: operative Linux/systemd activation denied"


@dataclass(frozen=True)
class Snapshot:
    domain: Domain
    gate_locked: bool
    retained: bool


@dataclass(frozen=True)
class ReaperReport:
    inventory: tuple[Process, ...]
    exits: tuple[Exit, ...]
    streams: tuple[str, ...]
    eof: tuple[str, ...]
    science_ok: bool
    science_sha256: str | None


@dataclass(frozen=True)
class BirthSample:
    birth: Birth
    pidfd: int
    stat_data: bytes
    cgroup_data: bytes


class BoundManager(Protocol):
    """Missing PID-1 integration. No stock-systemd implementation.

    All mutations compare the complete reservation, not names. A fence
    serializes explicit operations with manager jobs and excludes replacement
    or admission; it must not block independent deadline/stop dispatch.
    """

    def authorize(self, admission: Admission) -> bool: ...
    def arm(self, domain: Domain, deadlines: Deadlines) -> tuple[Domain, Deadlines]: ...
    def stage(self, domain: Domain, requests: tuple, limits: tuple) -> Snapshot: ...
    def snapshot(self, domain: Domain) -> Snapshot: ...
    def fence(self, domain: Domain) -> ContextManager[None]: ...
    def start(self, domain: Domain, receipt: OpenReceipt) -> BirthSample: ...
    def lock_gate(self, domain: Domain, reason: str) -> Stop: ...
    def publish_stop(self, result: Stop) -> Stop: ...
    def stop_status(self, domain: Domain) -> Stop | None: ...
    def reaper_export(self, domain: Domain) -> ReaperReport: ...
    def release(self, domain: Domain, receipt: ClosureReceipt) -> Snapshot: ...


def _process(process, domain):
    return (
        isinstance(process, Process) and type(process.pid) is int and process.pid > 0
        and type(process.start) is int and process.start >= 0
        and isinstance(process.pidfd_ref, str) and 0 < len(process.pidfd_ref) <= 128
        and process.member in domain.objects
    )


def _labels(items):
    return (type(items) is tuple and len(items) <= 16
            and all(isinstance(item, str) and 0 < len(item) <= 128 for item in items)
            and len(set(items)) == len(items))


def _terminal(status):
    if type(status) is not int or not 0 <= status <= 0xffff:
        return False
    return status & 0xff == 0 or (status <= 0xff and 1 <= (status & 0x7f) <= 64)


class LinuxPlatform:
    def __init__(self, *, manager: BoundManager, clock, groups, units):
        if any(port is None for port in (manager, clock, groups, units)):
            raise Denied(INACTIVE)
        self.manager = manager
        self.clock = clock
        self.groups = groups
        self.units = units
        self.reservation = None
        self.deadlines = None
        self.staged = False
        self.start_attempted = False
        self.released_receipt = None

    def authorized(self, admission):
        if self.reservation is not None or not valid_admission(admission):
            return False
        validate_domain(admission.domain)
        if self.manager.authorize(admission) is not True:
            return False
        self.reservation = admission
        return True

    def _bound(self, domain):
        if self.reservation is None or domain != self.reservation.domain:
            raise Denied("unbound operation")

    def arm(self, domain, deadlines):
        self._bound(domain)
        if self.deadlines is not None or deadlines != Deadlines(self.reservation.t0):
            raise Denied("incorrect or repeated arming")
        if self.manager.arm(domain, deadlines) != (domain, deadlines):
            raise Denied("unconfirmed independent arming")
        self.deadlines = deadlines

    def _snapshot(self, domain, *, locked=None, read_units=True):
        snapshot = self.manager.snapshot(domain)
        if (not isinstance(snapshot, Snapshot) or snapshot.domain != domain
                or snapshot.retained is not True or type(snapshot.gate_locked) is not bool
                or (locked is not None and snapshot.gate_locked is not locked)):
            raise Denied("manager identity, retention or gate changed")
        if read_units:
            self.units.verify(domain)
        for group in domain.objects:
            self.groups.verify(group)
        return snapshot

    def stage_held(self, domain):
        self._bound(domain)
        if self.staged or self.deadlines is None or self.clock.now() >= self.deadlines.fallback:
            raise Denied("staging outside armed admission")
        with self.manager.fence(domain):
            staged = self.manager.stage(domain, transient(domain), TASK_LIMITS)
            if (not isinstance(staged, Snapshot) or staged.domain != domain
                    or staged.gate_locked is not True or staged.retained is not True):
                raise Denied("unconfirmed pre-start retention")
            self._snapshot(domain, locked=True)
            self._blank_limits(domain)
        self.staged = True
        return domain

    def _blank_limits(self, domain):
        for index, (group, tasks) in enumerate(zip(domain.objects, TASK_LIMITS, strict=True)):
            self.groups.verify_limits(group, tasks, branching=index in (0, 1, 3))
            if self.groups.population(group).populated is not False:
                raise Denied("unexpected population before admission")

    def start_once(self, domain, receipt):
        self._bound(domain)
        if self.start_attempted or not self.staged or not isinstance(receipt, OpenReceipt) or not (
            sha256_text(receipt.binding) and sha256_text(receipt.record_sha256)
        ):
            raise Denied("missing staged domain or durable OPEN")
        with self.manager.fence(domain):
            self._snapshot(domain, locked=True)
            self._blank_limits(domain)
            if self.clock.now() >= self.deadlines.fallback:
                raise Denied("absolute admission deadline reached")
            self.start_attempted = True
            sample = self.manager.start(domain, receipt)
            if (not isinstance(sample, BirthSample) or type(sample.stat_data) is not bytes
                    or type(sample.cgroup_data) is not bytes
                    or not 0 < len(sample.stat_data) <= 4096 or not 0 < len(sample.cgroup_data) <= 4096):
                raise Denied("missing Linux birth sample")
            birth = sample.birth
            if (not isinstance(birth, Birth) or birth.domain != domain or not _process(birth.supervisor, domain)
                    or birth.supervisor.member != domain.objects[2] or not birth.streams or not _labels(birth.streams)):
                raise Denied("invalid bound supervisor birth")
            verify_process(birth.supervisor, sample.pidfd, sample.stat_data, sample.cgroup_data, self.groups)
            self._snapshot(domain)
        return birth

    def _check_stop(self, domain, stop):
        now = self.clock.now()
        if (not isinstance(stop, Stop) or stop.domain != domain or stop.gate_locked is not True
                or stop.reason not in ("normal", "fault", "persistence", "fallback", "supervisor")
                or type(stop.trigger) is not int or not self.deadlines.t0 <= stop.trigger <= now
                or (stop.reason == "fallback" and stop.trigger != self.deadlines.fallback)):
            raise Denied("unbound or incomplete gate receipt")
        if stop.dispatch is not None or stop.acknowledged is not None:
            if (stop.reason == "normal" or type(stop.dispatch) is not int
                    or type(stop.acknowledged) is not int
                    or not stop.trigger <= stop.dispatch <= stop.acknowledged <= now):
                raise Denied("inconsistent stop times")
        return stop

    def stop_status(self, domain):
        self._bound(domain)
        if self.staged:
            self._snapshot(domain)
        stop = self.manager.stop_status(domain)
        return None if stop is None else self._check_stop(domain, stop)

    def stop(self, domain, reason):
        self._bound(domain)
        if self.deadlines is None or reason not in ("normal", "fault", "persistence"):
            raise Denied("invalid stop request")
        with self.manager.fence(domain):
            stop = self._check_stop(domain, self.manager.lock_gate(domain, reason))
            if stop.reason != reason or stop.dispatch is not None:
                raise Denied("gate reply does not match explicit request")
            if not self.staged:
                # The independently armed manager still owns partial staging.
                raise Denied("no verified slice for client stop")
            self._snapshot(domain, locked=True, read_units=False)
            if reason == "normal":
                return stop
            dispatch = self.clock.now()
            self.groups.kill(domain.objects[0])
            result = Stop(domain, reason, stop.trigger, True, dispatch, self.clock.now())
            if self.manager.publish_stop(result) != result:
                raise Denied("stop write acknowledgement was not correlated")
            return result

    def observe(self, domain):
        self._bound(domain)
        with self.manager.fence(domain):
            self._snapshot(domain, locked=True)
            report = self.manager.reaper_export(domain)
            if (not isinstance(report, ReaperReport) or type(report.inventory) is not tuple
                    or not 1 <= len(report.inventory) <= 4 or type(report.exits) is not tuple
                    or len(report.exits) != len(report.inventory)
                    or not all(_process(process, domain) for process in report.inventory)
                    or not _labels(report.streams) or not _labels(report.eof)
                    or type(report.science_ok) is not bool
                    or (report.science_ok and not sha256_text(report.science_sha256))
                    or not all(isinstance(event, Exit) and event.exited is True and event.reaped is True
                               and _terminal(event.wait_status) and isinstance(event.reaper_ref, str)
                               and 0 < len(event.reaper_ref) <= 128 for event in report.exits)):
                raise Denied("missing or unqualified reaper export")
            populations = tuple(self.groups.population(group) for group in domain.objects)
            self._snapshot(domain, locked=True)
            return Closure(domain, domain, self.clock.now(), True, True, report.inventory,
                           report.exits, report.streams, report.eof, populations,
                           report.science_ok, report.science_sha256)

    def release(self, domain, receipt):
        self._bound(domain)
        if self.released_receipt is not None or not isinstance(receipt, ClosureReceipt) or not (
            sha256_text(receipt.binding) and sha256_text(receipt.record_sha256)
            and type(receipt.confirmed_at) is int and self.deadlines is not None
            and self.deadlines.t0 <= receipt.confirmed_at <= self.clock.now()
        ):
            raise Denied("unconfirmed durable closure")
        with self.manager.fence(domain):
            self._snapshot(domain, locked=True)
            if any(self.groups.population(group).populated is not False for group in domain.objects):
                raise Denied("not empty at retention release")
            released = self.manager.release(domain, receipt)
            if (not isinstance(released, Snapshot) or released.domain != domain
                    or released.gate_locked is not True or released.retained is not False):
                raise Denied("retention release not correlated")
        self.released_receipt = receipt


class Candidate:
    """Compose the historical state machine with an explicitly granted single run."""

    def __init__(self, *, ledger, platform):
        if ledger is None or not isinstance(platform, LinuxPlatform):
            raise Denied(INACTIVE)
        self.ledger = ledger
        self.platform = platform
        self.backend = Backend(ledger, platform.clock, platform)

    def begin(self, admission):
        if admission != self.ledger.admission:
            raise Denied("admission differs from administrative grant")
        self.backend.begin(admission)

    def poll(self):
        self.backend.poll()

    def fail(self):
        self.backend.fail()

    def finish(self):
        if not self.backend.finish():
            return False
        self.ledger.complete(self.platform.released_receipt)
        return True


if __name__ == "__main__":
    raise SystemExit(INACTIVE)
