"""Synthetic private storage: pinned F02 journal plus bounded F04-style publication."""

from contextlib import ExitStack
import os

from .communication import STEPS, canonical, decode
from .sources import require, sha

VERSION = "MDP01-F01-EVIDENCE-v0.1.0"
DB_LIMIT = 128 * 1024
INTENT_LIMIT = 4096  # Same bounded writer as F02 receipts.
CHECKPOINT_LIMIT = 8192
BINDING_LIMIT = 1024
CLOSURE_LIMIT = 1024
RECEIPT_LIMIT = 4096  # Pinned F02 maximum, checked on construction.
EVIDENCE_LIMIT = (DB_LIMIT + BINDING_LIMIT + CLOSURE_LIMIT
                  + STEPS * (INTENT_LIMIT + CHECKPOINT_LIMIT + RECEIPT_LIMIT))
PENDING = "checkpoint.pending"


def intent_name(ordinal):
    return f"intent-{ordinal:02d}.json"


def checkpoint_name(ordinal):
    return f"checkpoint-{ordinal:02d}.json"


def document(value, limit):
    raw = canonical(value) + b"\n"
    require(len(raw) <= limit, "evidence record exceeds bound")
    return raw


def intent_doc(binding, previous, intent, req, reply):
    return {"binding": binding, "previous_checkpoint": previous, "intent": intent.data(),
            "request": decode(req), "proposal": decode(reply)}


def checkpoint_doc(binding, intent_raw, head, req, reply):
    return {"binding": binding, "intent_sha256": sha(intent_raw), "journal_head": head,
            "request": decode(req), "update": decode(reply)}


class Evidence:
    def __init__(self, journal, durability, root):
        require(journal.MAX_RECEIPT_BYTES == RECEIPT_LIMIT, "receipt cap disagreement")
        self.journal, self.durability, self.root = journal, durability, root
        self.journal_root = root / "journal"

    def initialize(self, session, raw):
        self.journal.fsync_dir(self.root.parent)
        self.write("binding.json", raw, BINDING_LIMIT)
        writer = self.journal.SyntheticJournal.create(self.journal_root, session)
        try:
            # F02's initial fixed schema fits; narrow its page limit before any step.
            conn = writer._conn
            page_size = conn.execute("PRAGMA page_size").fetchone()[0]
            pages = DB_LIMIT // page_size
            require(conn.execute(f"PRAGMA max_page_count={pages}").fetchone() == (pages,),
                    "synthetic SQLite page cap not set")
        except BaseException:
            writer.close()
            raise
        return writer

    def write(self, name, raw, limit):
        require(len(raw) <= limit, "evidence write exceeds bound")
        self.journal.write_receipt(self.root / name, raw)

    def read(self, name, limit):
        path = self.root / name
        self.journal.private_file(path)
        with path.open("rb") as file:
            raw = file.read(limit + 1)
        require(0 < len(raw) <= limit, "evidence read exceeds bound")
        return raw

    def publish(self, ordinal, raw):
        # F04: synced pending file, no-overwrite link, remove pending, sync
        # directory, then exact readback. A failure at any point is terminal.
        require(len(raw) <= CHECKPOINT_LIMIT, "checkpoint exceeds bound")
        pending = self.root / PENDING
        name = checkpoint_name(ordinal)
        fd = os.open(pending, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "wb") as file:
            require(file.write(raw) == len(raw), "short checkpoint write")
            file.flush()
            os.fsync(file.fileno())
        self._link(pending, self.root / name)
        pending.unlink()
        self.journal.fsync_dir(self.root)
        require(self.read(name, CHECKPOINT_LIMIT) == raw, "checkpoint readback mismatch")

    def _link(self, pending, target):
        os.link(pending, target, follow_symlinks=False)

    def sync_commit(self, ordinal):
        # F03-B's descriptor/private-file checks; no qualified mount assumed.
        d, j = self.durability, self.journal
        with ExitStack() as stack:
            root = stack.enter_context(d.opened(self.root))
            directory = stack.enter_context(d.opened("journal", at=root))
            receipts = stack.enter_context(d.opened(j.RECEIPTS, at=directory))
            database = stack.enter_context(d.opened(j.DB, at=directory, directory=False))
            receipt = stack.enter_context(d.opened(f"{ordinal:04d}.json", at=receipts, directory=False))
            for fd in (receipt, database, receipts, directory, root):
                d.private(fd, directory=fd not in (receipt, database))
                os.fsync(fd)

    def audit(self, session, head, ordinal):
        require((self.journal_root / self.journal.DB).stat().st_size <= DB_LIMIT,
                "synthetic database cap exceeded")
        result = self.journal.audit(self.journal_root, session, expected_head=head)
        require(result.status == "VERIFIED-LOCAL-SYNTHETIC", f"journal audit: {result.reason}")
        require(result.head == head and len(result.records) == ordinal, "journal prefix mismatch")
        return result.records


class CommitGate:
    """One audit-backed grant. Never accepts evidence from the learner."""

    def __init__(self, evidence, session, intent, bound_intent):
        self.evidence, self.session, self.intent = evidence, session, intent
        self.bound_intent = bound_intent
        self.issued = False

    def authorize(self, after):
        require(not self.issued, "commit gate already consumed")
        self.issued = True
        e, i = self.evidence, self.intent
        _, head = e.journal.make_record(i, after)
        require(e.read(intent_name(i.ordinal), INTENT_LIMIT) == self.bound_intent,
                "pre-outcome intent differs")
        records = e.audit(self.session, head, i.ordinal)
        require(records[-1] == e.journal.receipt_for(i, after, head), "commit/receipt disagreement")
        return head
