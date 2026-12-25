"""Administrative contract; all times are integer milliseconds on one boot clock."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol


class Denied(RuntimeError):
    """No administrative operation was authorized."""


class Phase(StrEnum):
    PREPARED = "PREPARED"
    RUNNING = "RUNNING"
    STOP_REQUESTED = "STOP_REQUESTED"
    CLEANUP_PENDING = "CLEANUP_PENDING"
    CLOSED_VERIFIED = "CLOSED_VERIFIED"
    HOLD_UNRESOLVED = "HOLD_UNRESOLVED"


class Science(StrEnum):
    BLOCKED = "BLOCKED"
    PENDING = "PENDING"
    PASS = "PASS"
    FAIL = "FAIL"


@dataclass(frozen=True)
class Session:
    target: str
    boot: str
    run: str


@dataclass(frozen=True)
class Cgroup:
    path: str
    mount: int
    device: int
    inode: int
    directory_ref: str
    events_ref: str


@dataclass(frozen=True)
class Domain:
    session: Session
    generation: str
    slice_unit: str
    service_unit: str
    invocation: str
    objects: tuple[Cgroup, ...]  # ordered: slice, service, work tree, required leaves


@dataclass(frozen=True)
class Admission:
    owner_decision: str
    token: str
    source_sha256: str
    candidate_sha256: str
    domain: Domain
    t0: int


@dataclass(frozen=True)
class Deadlines:
    t0: int

    @property
    def fallback(self) -> int:
        return self.t0 + 6000

    @property
    def total(self) -> int:
        return self.t0 + 14000

    def cleanup(self, trigger: int) -> int:
        return min(trigger + 8000, self.total)


@dataclass(frozen=True)
class OpenReceipt:
    binding: str
    record_sha256: str


@dataclass(frozen=True)
class ClosureReceipt:
    binding: str
    record_sha256: str
    confirmed_at: int


@dataclass(frozen=True)
class Stop:
    domain: Domain
    reason: str
    trigger: int
    gate_locked: bool
    dispatch: int | None
    acknowledged: int | None


@dataclass(frozen=True)
class Process:
    pid: int
    start: int
    pidfd_ref: str
    member: Cgroup


@dataclass(frozen=True)
class Birth:
    domain: Domain
    supervisor: Process
    streams: tuple[str, ...]


@dataclass(frozen=True)
class Exit:
    process: Process
    exited: bool
    reaped: bool
    wait_status: int | None
    reaper_ref: str | None


@dataclass(frozen=True)
class Population:
    before: Cgroup
    populated: bool | None
    after: Cgroup


@dataclass(frozen=True)
class Closure:
    before: Domain
    after: Domain
    observed: int
    gate_locked: bool
    retained: bool
    inventory: tuple[Process, ...]
    exits: tuple[Exit, ...]
    streams: tuple[str, ...]
    eof: tuple[str, ...]
    populations: tuple[Population, ...]
    # Trusted observer's result; absent data must not be inferred from physical closure.
    science_ok: bool
    science_sha256: str | None


class Clock(Protocol):
    def now(self) -> int: ...


class Platform(Protocol):
    """Bound administrative operations; arm/STOP cannot depend on ledger or inner I/O."""

    def authorized(self, admission: Admission) -> bool: ...
    def arm(self, domain: Domain, deadlines: Deadlines) -> None: ...
    def stage_held(self, domain: Domain) -> Domain: ...
    def start_once(self, domain: Domain, receipt: OpenReceipt) -> Birth: ...
    def stop_status(self, domain: Domain) -> Stop | None: ...
    def stop(self, domain: Domain, reason: str) -> Stop: ...
    def observe(self, domain: Domain) -> Closure: ...
    def release(self, domain: Domain, receipt: ClosureReceipt) -> None: ...


class AdministrativeBackend(Protocol):
    def begin(self, admission: Admission) -> None: ...
    def poll(self) -> None: ...
    def fail(self) -> None: ...
    def finish(self) -> bool: ...
