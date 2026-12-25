"""The 18 serial F03 cases. Fault hooks never run in the integrated F02 learner."""

from contextlib import closing
import errno
import os
from unittest.mock import patch

from ..exp01_mdp01_f01 import communication as wire, environment, persistence as legacy
from ..exp01_mdp01_f02 import contract
from . import adapter, storage

require = storage.require
BEFORE = environment.EIGHT[0][0]


class FixtureEndpoint:
    """Contract double for component cases. Actual isolation is tested separately."""

    def __init__(self):
        self.calls = []

    def run(self, raw, *, mode, deadline, verify):
        self.calls.append(wire.decode(raw)["request"]["seq"])
        reply = contract.answer(wire, self.model, raw)
        verify(reply)
        return reply


def must_hold(call, text):
    try:
        call()
    except Exception as exc:
        require(text in str(exc), f"unexpected error: {exc}")
        return
    raise AssertionError(f"expected refusal: {text}")


def start(location, root, deadline):
    stub = FixtureEndpoint()
    session = adapter.Session(location, root, stub, steps=1, deadline=deadline)
    stub.model = session.model
    return session, stub


def terminal(session):
    j = session.journal
    return j.parse_canonical(storage.read(j, session.case / "terminal.json").decode().rstrip("\n"))


def stopped(session, stub, seq, phase):
    t = terminal(session)
    require(session.status == t["status"] == "HOLD" and t["closed"]
            and t["phase"] == phase and t["steps"] == 0 and stub.calls == seq,
            "failure phase, cleanup or learner release differs")
    must_hold(lambda: session.step(BEFORE), "held")
    return t


def facts(session):
    root, j = session.evidence.journal_root, session.journal
    # Forensics only: immutable, no SQLite recovery. Pending/sidecars prevent acceptance.
    with closing(j.connect(root, "ro")) as conn:
        count = conn.execute("SELECT COUNT(*) FROM experience").fetchone()[0]
        pending = j.check_pending(conn) is not None
    return {"rows": count, "pending": pending,
            "receipts": sorted(p.name for p in (root / j.RECEIPTS).iterdir()),
            "sidecars": sorted(p.name for p in root.iterdir() if p.name not in (j.DB, j.RECEIPTS))}


def t01(s, stub):
    statements = []
    s._writer._conn.set_trace_callback(statements.append)
    s.step(BEFORE)
    markers = [stmt for stmt in statements if stmt in ("BEGIN IMMEDIATE", "COMMIT", "ROLLBACK")]
    require(markers == ["BEGIN IMMEDIATE", "COMMIT"] * 3 and not s._writer._conn.in_transaction,
            "unexpected SQLite transaction trace")
    settings = s.evidence.verify_settings(s._writer)
    s.finish()
    return {"transactions": markers, "effective": settings}


def t02(s, stub):
    s.step(BEFORE)
    state = s.finish()
    result = facts(s)
    records = s.evidence.audit(s.session, state.head, 1)
    require(result == {"rows": 1, "pending": False, "receipts": ["0001.json"], "sidecars": []}
            and records[0].head == state.head, "journal or receipt not finalized")
    return result


def t04(s, stub):
    with patch.object(s._writer, "confirm", return_value=None):
        must_hold(lambda: s.step(BEFORE), "0001.json")
    result = stopped(s, stub, [0], "commit-verification")
    require(facts(s)["rows"] == 0, "unexpected commit")
    return result


def t07(s, stub):
    sync = s.evidence.sync_commit
    receipt = s.evidence.journal_root / s.journal.RECEIPTS / "0001.json"

    def tamper(ordinal):
        with receipt.open("r+b") as file:
            file.write(b"!")
            file.flush()
            os.fsync(file.fileno())
        sync(ordinal)

    with patch.object(s.evidence, "sync_commit", tamper):
        must_hold(lambda: s.step(BEFORE), "receipt mismatch")
    require(facts(s)["rows"] == 1, "expected committed row")
    return stopped(s, stub, [0], "commit-verification")


def t08(s, stub):
    with patch.object(s._endpoint, "_authorize_update", side_effect=InterruptedError("before update")):
        must_hold(lambda: s.step(BEFORE), "before update")
    require(facts(s)["receipts"] == ["0001.json"], "commit not retained")
    require(not (s.evidence.root / legacy.checkpoint_name(1)).exists(), "unexpected checkpoint")
    return stopped(s, stub, [0], "model-update")


def t09(s, stub):
    with patch.object(s.evidence, "_link", side_effect=InterruptedError("before checkpoint link")):
        must_hold(lambda: s.step(BEFORE), "before checkpoint link")
    raw = s.evidence.read(legacy.PENDING, legacy.CHECKPOINT_LIMIT)
    require(not (s.evidence.root / legacy.checkpoint_name(1)).exists(), "checkpoint published")
    return stopped(s, stub, [0, 1], "checkpoint") | {"pending_checkpoint_sha256": adapter.sha(raw)}


def t10(s, stub):
    audit = s.evidence.audit

    def wrong_anchor(session, head, ordinal):
        return audit(session, "f" * 64 if ordinal == 1 else head, ordinal)

    with patch.object(s.evidence, "audit", side_effect=wrong_anchor):
        must_hold(lambda: s.step(BEFORE), "expected-head mismatch")
    return stopped(s, stub, [0], "commit-verification")


def t11(s, stub):
    actual = s.step(BEFORE)
    s.finish()
    result = adapter.reopen(s.location, s.case, s.terminal_sha)
    require(result == actual and wire.model_data(s.model, result) == wire.model_data(s.model, actual),
            "reconstructed model differs")
    return {"state": wire.model_data(s.model, result)}


def t12(s, stub):
    s.step(BEFORE)
    s.interrupt()
    require(len(s.evidence.audit(s.session, s.state.head, 1)) == 1, "completed prefix lost")
    must_hold(lambda: adapter.reopen(s.location, s.case, s.terminal_sha), "unbound F03 closure")
    return terminal(s)


def t13(s, stub):
    s.interrupt()
    must_hold(lambda: adapter.resume(s.case), "no automatic")
    must_hold(lambda: adapter.launch(), "NOT AUTHORIZED")
    must_hold(lambda: adapter.Session(s.location, s.case, stub, steps=1, deadline=s.deadline), "fresh")
    return stopped(s, stub, [], "ready")


def t14(s, stub):
    exchange = s.channel.exchange

    def repeat(raw):
        reply = exchange(raw)
        if wire.decode(raw)["seq"] == 1:
            return s._endpoint.exchange(raw)
        return reply

    with patch.object(s.channel, "exchange", repeat):
        must_hold(lambda: s.step(BEFORE), "sequence")
    require(facts(s)["rows"] == 1 and not (s.evidence.root / legacy.checkpoint_name(1)).exists(),
            "duplicate update affected persistence")
    return stopped(s, stub, [0, 1], "model-update")


def t16(s, stub):
    name = legacy.intent_name(1)
    write = s.evidence.write

    def oversized(artifact, raw, limit):
        write(artifact, b"x" * (limit + 1), limit)

    with patch.object(s.evidence, "write", oversized):
        must_hold(lambda: s.step(BEFORE), "evidence bound exceeded")
    require(not (s.evidence.root / name).exists() and facts(s)["rows"] == 0,
            "oversized evidence reached storage")
    must_hold(lambda: write("another.json", b"x", 1), "unregistered artifact")
    return stopped(s, stub, [0], "prediction")


def t17(s, stub):
    with patch.object(s.evidence, "sync_commit", side_effect=OSError(errno.EIO, "synthetic sync")):
        must_hold(lambda: s.step(BEFORE), "synthetic sync")
    require(facts(s)["receipts"] == ["0001.json"], "verified journal bytes not retained")
    t = stopped(s, stub, [0], "commit-verification")
    require(t["error"]["errno"] == errno.EIO, "missing sync failure evidence")
    return t


def t18(s, stub):
    receipt = s.evidence.journal_root / s.journal.RECEIPTS / "0001.json"
    partial = b'{"schem'
    publish = s.journal.write_receipt

    def inject(label):
        if label == "receipt-created":
            with receipt.open("r+b") as file:
                file.write(partial)
                file.flush()
                os.fsync(file.fileno())
            s.journal.fsync_dir(receipt.parent)
            raise OSError(errno.ENOSPC, "synthetic partial receipt")

    def publish_with_receipt_fault(path, raw):
        if path != receipt:
            return publish(path, raw)
        with patch.object(s.journal, "_checkpoint", inject):
            return publish(path, raw)

    with patch.object(s.journal, "write_receipt", publish_with_receipt_fault):
        must_hold(lambda: s.step(BEFORE), "synthetic partial receipt")
    t = stopped(s, stub, [0], "commit")
    result = facts(s)
    require(t["error"]["errno"] == errno.ENOSPC and result["rows"] == 1 and result["pending"]
            and storage.read(s.journal, receipt) == partial
            and s.journal.audit(s.evidence.journal_root, s.session).status == "HOLD",
            "partial transition evidence lost or accepted")
    must_hold(lambda: adapter.reopen(s.location, s.case, s.terminal_sha), "unbound F03 closure")
    return {"terminal": t, "journal": result, "partial_receipt_sha256": adapter.sha(partial)}


def child_case(location, root, deadline, case):
    point = {"T03": None, "T05": "experience-before-commit", "T06": "experience-after-commit"}[case]
    read_fd, write_fd = os.pipe()
    pid = os.fork()
    if pid == 0:
        os.close(read_fd)
        try:
            session, stub = start(location, root, deadline)

            def at(label):
                if label == point:
                    # Check that the only endpoint exchange was the prediction.
                    os._exit(73 if stub.calls == [0] else 74)

            with patch.object(session.journal, "_checkpoint", at):
                state = session.step(BEFORE)
            session.finish()
            message = (session.terminal_sha + state.fingerprint()).encode("ascii")
            os._exit(0 if os.write(write_fd, message) == len(message) else 74)
        except BaseException:
            import traceback
            traceback.print_exc()
            os._exit(74)
    os.close(write_fd)
    try:
        _, wait = os.waitpid(pid, 0)
        message = os.read(read_fd, 129).decode("ascii")
    finally:
        os.close(read_fd)
    status = os.waitstatus_to_exitcode(wait)
    if case == "T03":
        require(status == 0 and len(message) == 128, "controlled writer exit failed")
        restored = adapter.reopen(location, root, message[:64])
        require(restored.fingerprint() == message[64:], "model after writer process exit differs")
        return {"exit": status, "model": message[64:], "terminal_sha256": message[:64]}
    require(status == 73 and not message, f"crash checkpoint not reached: {status}")
    j = location.journal
    doc = j.parse_canonical(storage.read(j, root / "session.json").decode().rstrip("\n"))
    evidence = storage.Evidence(location, root / doc["session"], 1)
    audit = j.audit(evidence.journal_root, doc["session"])
    with closing(j.connect(evidence.journal_root, "ro")) as conn:
        rows = conn.execute("SELECT COUNT(*) FROM experience").fetchone()[0]
        pending = j.check_pending(conn)
    require(audit.status == "HOLD" and pending is not None and rows == (case == "T06")
            and not list((evidence.journal_root / j.RECEIPTS).iterdir())
            and not (evidence.root / legacy.checkpoint_name(1)).exists(), "crash boundary differs")
    must_hold(lambda: adapter.reopen(location, root, "0" * 64), "missing F03 closure")
    return {"exit": status, "rows": rows, "audit": audit.reason, "pending": True,
            "artifacts": sorted(p.name for p in evidence.journal_root.iterdir())}


def t15(location, root):
    alias = root / "alias"
    alias.symlink_to(location.parent, target_is_directory=True)

    def check(path):
        with location.checked(path):
            raise AssertionError("path unexpectedly accepted")

    must_hold(lambda: check(alias), "redirected")
    must_hold(lambda: check(location.parent.with_name("exp01-r02-persistence")), "unapproved")
    require({p.name for p in root.iterdir()} == {"alias"}, "forbidden path received evidence")
    return {"redirect": "refused", "historical_sibling": "refused"}


def run_case(location, root, deadline, case):
    if case in ("T03", "T05", "T06"):
        return child_case(location, root, deadline, case)
    if case == "T15":
        return t15(location, root)
    session, stub = start(location, root, deadline)
    try:
        return globals()[case.lower()](session, stub)
    finally:
        if session.status == "ACTIVE":
            session.interrupt()
