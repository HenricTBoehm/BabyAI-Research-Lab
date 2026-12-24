"""Pure synthetic session supervisor reference model. No operational authority."""
from dataclasses import dataclass, replace
from enum import Enum

WORK_MS = 240_000
TOTAL_MS = 300_000
TEST_MS = 20_000
CLEANUP_MS = 60_000
MAX_TASKS = 4
MAX_AS = 128 * 1024 * 1024
MAX_SUM_AS = 512 * 1024 * 1024
MAX_EVIDENCE = 128 * 1024 * 1024

class Phase(str, Enum):
    INITIALIZING = "INITIALIZING"
    RUNNING = "RUNNING"
    STOPPING = "STOPPING"
    CLEANUP = "CLEANUP"
    COMPLETED = "COMPLETED"
    HOLD = "HOLD"

@dataclass(frozen=True)
class Admission:
    session: str
    synthetic_authority: bool = False
    integrity: bool = False
    process_enforcement: bool = False
    address_enforcement: bool = False
    aggregate_storage_enforcement: bool = False
    deadline_enforcement: bool = False
    cleanup_capability: bool = False
    isolation: bool = False

    def valid(self, session):
        return (type(self.session) is str and self.session == session
                and all(getattr(self, name) is True for name in (
                    "synthetic_authority", "integrity", "process_enforcement",
                    "address_enforcement", "aggregate_storage_enforcement",
                    "deadline_enforcement", "cleanup_capability", "isolation")))

@dataclass(frozen=True)
class Sample:
    # Each entry represents a synthetic task's entire address-space bound.
    task_as_bytes: tuple[int, ...]
    evidence_bytes: int

    def valid(self):
        return (type(self.task_as_bytes) is tuple
                and 1 <= len(self.task_as_bytes) <= MAX_TASKS
                and all(type(n) is int and 0 <= n <= MAX_AS for n in self.task_as_bytes)
                and sum(self.task_as_bytes) <= MAX_SUM_AS
                and type(self.evidence_bytes) is int
                and 0 <= self.evidence_bytes <= MAX_EVIDENCE)

@dataclass(frozen=True)
class CommitProof:
    session: str
    ordinal: int
    record: str
    durable: bool
    receipt: bool
    head: bool

    def valid(self, session, ordinal):
        return (self.session == session and type(self.ordinal) is int
                and self.ordinal == ordinal and type(self.record) is str
                and 0 < len(self.record) <= 128 and self.durable is True
                and self.receipt is True and self.head is True)

@dataclass(frozen=True)
class FinishProof:
    session: str
    all_workload_gone: bool
    pipes_closed: bool
    no_pending: bool
    evidence_verified: bool
    integrity: bool

    def valid(self, session):
        return self.session == session and all(getattr(self, field) is True for field in (
            "all_workload_gone", "pipes_closed", "no_pending", "evidence_verified", "integrity"))

@dataclass(frozen=True)
class Event:
    session: str
    at_ms: int  # elapsed monotonic time since admission attempt, supplied synthetically
    kind: str
    sample: Sample | None = None
    proof: Admission | CommitProof | FinishProof | None = None
    ordinal: int | None = None
    record: str | None = None

@dataclass(frozen=True)
class State:
    session: str
    planned_tests: int
    phase: Phase = Phase.INITIALIZING
    now_ms: int = 0
    admitted: bool = False
    started: int = 0
    finished: int = 0
    active_since: int | None = None
    stop_since: int | None = None
    pending: str | None = None
    commit_ordinals: tuple[int, ...] = ()
    committed: tuple[str, ...] = ()
    updated: tuple[str, ...] = ()
    violations: tuple[str, ...] = ()
    cleanup_verified: bool = False

def initial(session: str, planned_tests: int = 11) -> State:
    if type(session) is not str or not session.startswith("SYNTHETIC-") or len(session) > 96:
        raise ValueError("synthetic session required")
    if type(planned_tests) is not int or not 1 <= planned_tests <= 11:
        raise ValueError("bounded test plan required")
    return State(session, planned_tests)

def fault(s: State, reason: str, triggered_at: int | None = None) -> State:
    phase = (Phase.HOLD if not s.admitted else
             Phase.CLEANUP if s.phase is Phase.CLEANUP else Phase.STOPPING)
    return replace(s, phase=phase, stop_since=(s.stop_since if s.stop_since is not None else
                   s.now_ms if triggered_at is None else triggered_at),
                   violations=s.violations + (reason,))

def advance(s: State, e: Event) -> State:
    if s.phase in (Phase.HOLD, Phase.COMPLETED):
        return s
    if type(e) is not Event or e.session != s.session:
        return fault(s, "wrong-event-or-session")
    if type(e.at_ms) is not int or e.at_ms < s.now_ms:
        return fault(s, "invalid-monotonic-time")
    s = replace(s, now_ms=e.at_ms)
    if s.now_ms >= TOTAL_MS:
        return replace(s, phase=Phase.HOLD, violations=s.violations + ("total-deadline",))
    if s.phase in (Phase.STOPPING, Phase.CLEANUP) and s.stop_since is not None and s.now_ms >= s.stop_since + CLEANUP_MS:
        return replace(s, phase=Phase.HOLD, violations=s.violations + ("cleanup-deadline",))
    if s.phase in (Phase.INITIALIZING, Phase.RUNNING):
        deadline = min(WORK_MS, s.active_since + TEST_MS if s.active_since is not None else WORK_MS)
        if s.now_ms >= deadline:
            if s.now_ms >= deadline + CLEANUP_MS:
                return replace(s, phase=Phase.HOLD, stop_since=deadline, violations=s.violations + ("deadline-and-cleanup-expired",))
            return fault(s, "work-or-test-deadline", deadline)
    if type(e.sample) is not Sample or not e.sample.valid():
        return fault(s, "resource-evidence-missing-or-invalid")
    if e.kind == "fault":
        return fault(s, "reported-failure")
    if s.phase is Phase.INITIALIZING:
        if e.kind == "admit" and type(e.proof) is Admission and e.proof.valid(s.session):
            return replace(s, phase=Phase.RUNNING, admitted=True)
        return fault(s, "admission-denied")
    if s.phase is Phase.RUNNING:
        if e.kind == "tick":
            return s
        if e.kind == "start-test":
            if (s.active_since is not None or s.started >= s.planned_tests or
                    type(e.ordinal) is not int or e.ordinal != s.started + 1):
                return fault(s, "test-start-denied")
            return replace(s, started=s.started + 1, active_since=s.now_ms)
        if e.kind == "commit":
            p = e.proof
            if (s.active_since is None or s.pending is not None or
                    type(p) is not CommitProof or not p.valid(s.session, s.started) or
                    p.record in s.committed or s.started in s.commit_ordinals):
                return fault(s, "commit-denied")
            return replace(s, pending=p.record, committed=s.committed + (p.record,),
                           commit_ordinals=s.commit_ordinals + (s.started,))
        if e.kind == "update":
            if (s.active_since is None or s.pending is None or e.record != s.pending
                    or type(e.ordinal) is not int or e.ordinal != s.started):
                return fault(s, "update-denied")
            return replace(s, pending=None, updated=s.updated + (e.record,))
        if e.kind == "finish-test":
            if (s.active_since is None or s.pending is not None or type(e.ordinal) is not int
                    or e.ordinal != s.started):
                return fault(s, "test-finish-denied")
            return replace(s, finished=s.finished+1, active_since=None)
        if e.kind == "finish-work":
            if s.finished != s.planned_tests or s.active_since is not None or s.pending is not None:
                return fault(s, "incomplete-work")
            return replace(s, phase=Phase.STOPPING, stop_since=s.now_ms)
        return fault(s, "unexpected-work-event")
    if s.phase is Phase.STOPPING:
        if e.kind == "begin-cleanup":
            return replace(s, phase=Phase.CLEANUP)
        return fault(s, "expected-cleanup")
    if s.phase is Phase.CLEANUP:
        if e.kind == "tick":
            return s
        if e.kind == "finish-cleanup":
            p = e.proof
            if type(p) is not FinishProof or not p.valid(s.session) or s.pending is not None:
                return replace(s, phase=Phase.HOLD, violations=s.violations + ("cleanup-unverified",))
            good = (not s.violations and s.finished == s.planned_tests and
                    s.active_since is None and s.pending is None)
            return replace(s, phase=Phase.COMPLETED if good else Phase.HOLD, cleanup_verified=True)
        return fault(s, "unexpected-cleanup-event")
    raise AssertionError("unknown phase")

def invariants(s: State):
    assert 0 <= s.finished <= s.started <= s.planned_tests
    assert len(set(s.committed)) == len(s.committed)
    assert len(set(s.updated)) == len(s.updated)
    assert s.updated == s.committed[:len(s.updated)]
    assert len(s.committed) <= s.started
    assert len(s.commit_ordinals) == len(s.committed)
    assert s.commit_ordinals == tuple(sorted(set(s.commit_ordinals)))
    assert all(1 <= n <= s.started for n in s.commit_ordinals)
    assert len(s.committed) - len(s.updated) == int(s.pending is not None)
    if s.pending is not None:
        assert s.pending == s.committed[-1]
    if s.phase is Phase.COMPLETED:
        assert s.admitted and s.cleanup_verified and not s.violations
        assert s.finished == s.planned_tests and s.pending is None
        assert s.active_since is None and s.now_ms < TOTAL_MS
        assert s.stop_since is not None and s.now_ms < s.stop_since + CLEANUP_MS
    if s.phase is Phase.RUNNING:
        assert s.admitted and not s.violations and s.now_ms < WORK_MS
    if not s.admitted:
        assert s.started == s.finished == 0 and not s.committed and not s.updated

def launch(*args, **kwargs):
    raise PermissionError("EXP-G03 NOT AUTHORIZED; reference model only")

if __name__ == "__main__":
    print("EXP-G03 NOT AUTHORIZED; reference model only")
    raise SystemExit(2)
