"""F05 DEVELOPMENT ONLY: finite symbolic custody model; no I/O, network, learner or DB."""
from dataclasses import dataclass, replace
from collections import deque

# Artificial model bounds, not operational parameters.
MAX_AGE = 2
TERMINAL = 2

def bit(n):
    return 1 << (n - 1) if n > 0 else 0

@dataclass(frozen=True, slots=True)
class State:
    mode: str = "LOCKED"
    genesis: bool = False
    db: int = 0
    receipt: int = 0
    witness: int = 0
    journal: int = 0              # durable transaction identities at the live witness
    ever: int = 0                 # ghost history; not used by transition guards
    prepared: int = 0
    disposed: int = 0             # append-only logical disposition; not a file deletion
    tx: int = 0
    submitted: bool = False
    queue: int = 0
    duplicated: bool = False
    wire_ack: bool = False
    ack_fresh: bool = True
    late_ack: bool = False
    fenced: int = 0
    authoritative: bool = True
    f02_trusted: bool = True
    head: int = -1               # independently retained latest head
    current: int = -1            # authenticated fresh read, symbolic
    age: int = 0
    staged: int = -1
    stored: int = 0              # currently retrievable regular archive versions
    archived_ever: int = 0       # immutable historical acceptance identities
    archive_wire: int = 0
    archive_known: int = 0
    replayed: int = 0
    incident: bool = False
    resolved: str = ""
    reviewed: bool = False
    resume_authorized: bool = False
    terminal_permit: bool = False
    released: bool = False       # historical release (not current usability)

def live(s):
    return s.authoritative and s.f02_trusted and s.current == s.head == s.witness

def clean(s):
    return s.db == s.receipt == s.witness

def within(s):
    return s.f02_trusted and s.head >= 0 and s.witness >= s.head and s.age < MAX_AGE

def archive_ok(s, n):
    return bool(s.stored & s.archive_known & bit(n))

def release_usable(s):
    return s.released and s.mode == "RELEASED" and live(s) and archive_ok(s, 1) and archive_ok(s, TERMINAL)

def choices(s):
    """Yield named enabled transitions. Each is deterministic; scheduling is nondeterministic."""
    def t(name, **changes):
        return name, replace(s, **changes)
    if s.mode == "LOCKED" and not s.genesis:
        # Abstract authorized fresh precondition + committed genesis. No actual enrollment.
        yield t("authorized_genesis", genesis=True, mode="BOOT")
    if s.genesis and s.authoritative and s.f02_trusted and s.witness >= s.head:
        if s.witness > s.head:
            yield t("confirm_head", head=s.witness, current=-1, age=0)
        if s.current != s.head and s.head >= 0:
            yield t("query_latest", current=s.head)
    if s.mode == "BOOT" and live(s):
        yield t("bind_genesis", mode="READY")
    if s.mode == "READY" and s.tx == 0 and clean(s) and within(s) and s.authoritative and s.witness < TERMINAL:
        n = s.witness + 1
        terminal_ok = n != TERMINAL or (live(s) and archive_ok(s, 1) and bool(s.replayed & bit(1)))
        if terminal_ok:
            yield t("prepare_terminal" if n == TERMINAL else "prepare_run",
                    mode="PENDING", tx=n, prepared=s.prepared | bit(n),
                    submitted=False, duplicated=False, wire_ack=False, ack_fresh=True,
                    late_ack=False, resolved="", reviewed=False, resume_authorized=False,
                    terminal_permit=s.terminal_permit or n == TERMINAL)
    if s.mode == "PENDING" and not s.submitted and within(s):
        if s.db < s.tx:
            yield t("local_db_commit", db=s.tx)
        elif s.receipt < s.tx:
            yield t("local_receipt_commit", receipt=s.tx)
        else:
            yield t("submit_once", submitted=True, queue=1)
    if s.queue == 1 and not s.duplicated:
        yield t("duplicate_message", queue=2, duplicated=True)
    if s.queue:
        yield t("drop_request", queue=s.queue-1)
        if s.authoritative:
            b = bit(s.tx)
            if s.fenced & b or s.journal & b or s.witness != s.tx-1:
                yield t("reject_or_duplicate_delivery", queue=s.queue-1)
            else:
                # A2: CAS and identity persist atomically on an authoritative line.
                yield t("deliver_commit", queue=s.queue-1, witness=s.tx,
                        journal=s.journal | b, ever=s.ever | b, wire_ack=True, current=-1)
    if s.wire_ack:
        yield t("drop_commit_ack", wire_ack=False)
        if s.mode == "PENDING" and s.ack_fresh and clean(s) and s.witness == s.tx and s.journal & bit(s.tx):
            yield t("accept_matching_ack", mode="ACK", wire_ack=False)
        else:
            yield t("retain_late_ack", wire_ack=False, late_ack=True)
    if s.mode == "ACK" and clean(s) and s.witness == s.tx and not s.queue and within(s):
        yield t("settle_regular", mode="READY", tx=0, submitted=False, duplicated=False,
                resolved="", reviewed=False, resume_authorized=False)
    if s.mode in ("PENDING", "ACK", "READY"):
        yield t("timeout_hold", mode="HOLD")
    if s.mode in ("PENDING", "ACK", "READY", "RELEASED"):
        yield t("restart_hold", mode="HOLD", ack_fresh=False, current=-1)
    if (s.mode in ("PENDING", "ACK") or (s.mode == "READY" and s.witness > s.head)) and s.age < MAX_AGE:
        age = s.age + 1
        yield t("tick", age=age, mode="HOLD" if age == MAX_AGE else s.mode)
    if s.mode in ("PENDING", "ACK"):
        yield t("reject_wrong_ack", mode="HOLD")
    if s.genesis and s.authoritative:
        # Detected restoration only: the copy is never promoted automatically.
        n = max(0, s.witness-1)
        yield t("restore_witness_copy", witness=n, journal=s.journal & ((1 << n)-1),
                db=min(s.db,n), receipt=min(s.receipt,n), authoritative=False,
                mode="HOLD", current=-1, wire_ack=False)
    if s.f02_trusted and s.head >= 0:
        yield t("lose_f02_continuity", f02_trusted=False, current=-1, mode="HOLD")
    if s.mode == "HOLD" and s.tx and s.authoritative:
        b = bit(s.tx)
        if not s.fenced & b:
            # Ideal atomic fence: close authority for this exact old mutation.
            # Delayed copies remain in queue and will be rejected, not magically erased.
            yield t("fence_old_mutation", fenced=s.fenced | b)
        if not s.resolved:
            if s.journal & b and s.witness == s.tx:
                yield t("read_positive_befund", resolved="COMMIT")
            elif s.fenced & b and not s.journal & b:
                yield t("read_final_noncommit", resolved="NONCOMMIT")
        if s.resolved and not s.reviewed and live(s):
            yield t("review_disposition", reviewed=True)
        if s.resolved == "NONCOMMIT" and s.reviewed:
            # Local DB/receipt may already be ahead. No repair or retry.
            yield t("retain_failed_attempt", mode="DISPOSED", disposed=s.disposed | b)
        if s.resolved == "COMMIT" and s.reviewed and live(s) and clean(s) and not s.queue:
            if archive_ok(s,s.tx) and s.replayed & b and not s.resume_authorized:
                yield t("authorize_abstract_resume", resume_authorized=True)
            if s.resume_authorized and archive_ok(s,s.tx) and s.replayed & b:
                # Logical disposition only; the original pending evidence remains in prepared.
                yield t("resume_next_step", mode="READY", tx=0, disposed=s.disposed | b,
                        submitted=False, duplicated=False, wire_ack=False,
                        resolved="", reviewed=False, resume_authorized=False)
    settled = s.tx == 0 or (s.mode == "HOLD" and s.resolved == "COMMIT" and s.reviewed)
    if live(s) and clean(s) and s.witness > 0 and settled:
        b = bit(s.witness)
        if s.staged != s.witness and not s.archived_ever & b:
            yield t("stage_regular", staged=s.witness)
        if s.staged == s.witness and not s.archived_ever & b:
            yield t("accept_regular", stored=s.stored | b, archived_ever=s.archived_ever | b, archive_wire=s.archive_wire | b, staged=-1)
    if s.staged != -1:
        yield t("partial_archive_lost", staged=-1, incident=True, mode="HOLD")
    for n in (1, 2):
        b = bit(n)
        if s.archive_wire & b:
            yield t(f"drop_archive_ack_{n}", archive_wire=s.archive_wire & ~b, mode="HOLD")
            if s.stored & b:
                yield t(f"accept_archive_ack_{n}", archive_wire=s.archive_wire & ~b,
                        archive_known=s.archive_known | b)
        if s.stored & b and not s.archive_known & b and s.mode == "HOLD":
            yield t(f"read_archive_befund_{n}", archive_known=s.archive_known | b)
        if archive_ok(s,n) and not s.replayed & b:
            yield t(f"quarantine_replay_{n}", replayed=s.replayed | b)
        if s.stored & b:
            yield t(f"archive_loss_{n}", stored=s.stored & ~b, mode="HOLD")
    if s.mode == "HOLD" and not s.incident:
        yield t("archive_incident", incident=True)
    if (s.mode == "READY" and s.tx == 0 and s.witness == TERMINAL and clean(s) and live(s)
            and s.terminal_permit and s.ever & bit(TERMINAL)
            and archive_ok(s,1) and archive_ok(s,TERMINAL) and s.replayed & bit(1) and not s.released):
        yield t("release_terminal", mode="RELEASED", released=True)

def invariants(s):
    """State properties, checked on reachable states within the declared search bound."""
    assert s.stored & ~s.archived_ever == 0, "archive without historic acceptance"
    assert s.journal & ~s.ever == 0, "live commits must appear in ghost history"
    assert s.journal == (1 << s.witness)-1, "CAS prefix"
    assert s.ever & ~s.prepared == 0, "commit without preparation"
    assert s.disposed & ~s.prepared == 0, "disposition without pending history"
    assert s.mode != "ACK" or (s.tx and s.journal & bit(s.tx)), "ACK without commit"
    assert s.resolved != "NONCOMMIT" or s.fenced & bit(s.tx), "noncommit without fence"
    assert s.mode != "RELEASED" or release_usable(s), "unusable released state"
    assert not s.released or s.terminal_permit and s.ever & bit(2), "release without terminal history"

def edge_invariants(s, name, n):
    invariants(n)
    assert n.head >= s.head, "independent history rolled back"
    assert s.archived_ever & ~n.archived_ever == 0, "archive history rewritten"
    if name == "accept_regular":
        assert not s.archived_ever & bit(s.staged), "archive version reused"
    assert s.ever & ~n.ever == 0, "ghost history rewritten"
    assert s.prepared & ~n.prepared == 0, "pending evidence erased"
    assert s.disposed & ~n.disposed == 0, "disposition erased"
    if name == "deliver_commit":
        assert not s.ever & bit(s.tx), "second historical commit"
    if s.mode == "HOLD":
        assert name not in ("submit_once", "prepare_run", "prepare_terminal", "release_terminal")
        assert n.mode != "READY" or name == "resume_next_step"
    if name == "release_terminal":
        assert live(s) and archive_ok(s,1) and archive_ok(s,2) and s.terminal_permit and clean(s)

def explore(max_depth=30, max_states=200_000):
    """Breadth-first bounded search; explicitly report bound/truncation, never claim proof."""
    start = State()
    seen = {start: 0}
    parents = {}
    queue = deque([start])
    edges = 0
    frontier = 0
    limit_hit = False
    while queue:
        s = queue.popleft()
        depth = seen[s]
        invariants(s)
        if depth == max_depth:
            frontier += 1
            continue
        for name, n in choices(s):
            try:
                edge_invariants(s,name,n)
            except AssertionError as exc:
                path = [name]
                cursor = s
                while cursor in parents:
                    cursor, label = parents[cursor]
                    path.append(label)
                raise AssertionError(f"{exc}; counterexample: {' -> '.join(reversed(path))}") from exc
            edges += 1
            if n not in seen:
                if len(seen) >= max_states:
                    limit_hit = True
                    continue
                seen[n] = depth+1
                parents[n] = (s, name)
                queue.append(n)
    return {"depth_bound": max_depth, "state_limit": max_states, "states": len(seen),
            "edges_checked": edges, "depth_frontier": frontier, "state_limit_hit": limit_hit,
            "released_states": sum(s.released for s in seen)}

def step(s, name):
    possible = dict(choices(s))
    if name not in possible:
        raise ValueError(f"{name} not enabled")
    n = possible[name]
    edge_invariants(s,name,n)
    return n

def trace(*names, initial=None):
    s = initial or State()
    for name in names:
        s = step(s,name)
    return s

def rollback_observation(observed_head, live_head):
    """A fixed linear valid chain only. Unknown suffix is deliberately not an alarm."""
    return "STALE" if live_head < observed_head else "NO_DETECTION_FROM_F02_ALONE"

if __name__ == "__main__":
    import json
    print(json.dumps(explore(), sort_keys=True))
