"""F02: controller-private, local synthetic journal; no execution or learning API.

Trusted single-process writer, fresh private directory; audit is read-only.
No restart writer, no repair, no retries, no actual seeds or pilot data.
"""
from contextlib import closing, contextmanager
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import sys
import threading

SCOPE = "SYNTHETIC-DEVELOPMENT-ONLY"
SCHEMA = "EXP-G01-F02-v0.1.0"
MAX_STEPS = 64
MAX_DB_BYTES = 1024*1024
MAX_RECEIPT_BYTES = 4096
ACTIONS = ("observe", "explore", "switch")
OBS = ("plain", "marked", "textured")
HEX = re.compile(r"[0-9a-f]{64}")
SESSION = re.compile(r"EXP-F02-SYNTHETIC-[A-Z0-9-]{1,48}")
APP_ID = 0x45585032
DB = "journal.sqlite3"
RECEIPTS = "receipts"
SCHEMA_SQL = (
    "CREATE TABLE metadata (singleton INTEGER PRIMARY KEY CHECK(singleton=1), manifest TEXT NOT NULL)",
    "CREATE TABLE pending (singleton INTEGER PRIMARY KEY CHECK(singleton=1), intent TEXT NOT NULL)",
    "CREATE TABLE experience (ordinal INTEGER PRIMARY KEY, payload TEXT NOT NULL, head TEXT NOT NULL UNIQUE)",
)
EXPECTED_SCHEMA = dict(zip(("metadata","pending","experience"),SCHEMA_SQL))
class Hold(RuntimeError):
    """No mutation or learning authorization follows an error."""

def launch(*args, **kwargs):
    raise Hold("EXP-G03 NOT AUTHORIZED; no exploration or pilot launch")

def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False)

def digest(data):
    return hashlib.sha256(canonical(data).encode("ascii")).hexdigest()

def is_hex(value):
    return type(value) is str and HEX.fullmatch(value) is not None

def require(condition, reason):
    if not condition:
        raise Hold(reason)

def manifest(session):
    require(type(session) is str and SESSION.fullmatch(session) is not None,
            "invalid synthetic session identity")
    return {"schema": SCHEMA, "scope": SCOPE, "session": session, "max_steps": MAX_STEPS}

def genesis(m):
    return digest(["F02-GENESIS", m])

@dataclass(frozen=True, slots=True)
class Intent:
    ordinal: int
    prior_head: str
    manifest: str
    action: str
    before: str
    identity: str

    def data(self):
        return {"ordinal": self.ordinal, "prior_head": self.prior_head,
                "manifest": self.manifest, "action": self.action,
                "before": self.before, "identity": self.identity}

@dataclass(frozen=True, slots=True)
class Receipt:
    """Local content/persistence evidence only, not a learner-release token."""
    ordinal: int
    manifest: str
    intent_id: str
    prior_head: str
    after: str
    head: str

@dataclass(frozen=True, slots=True)
class Audit:
    status: str
    reason: str
    head: str | None = None
    records: tuple[Receipt, ...] = ()

def make_intent(m, ordinal, prior, action, before):
    require(type(ordinal) is int and 1 <= ordinal <= MAX_STEPS and is_hex(prior),
            "invalid ordinal or prior head")
    require(type(action) is str and action in ACTIONS and type(before) is str and before in OBS,
            "invalid synthetic action or observation")
    md = digest(m)
    return Intent(ordinal, prior, md, action, before,
                  digest(["F02-INTENT", md, ordinal, prior, action, before]))

def make_record(i, after):
    require(type(after) is str and after in OBS, "invalid synthetic outcome")
    payload = {"intent": i.data(), "after": after}
    return payload, digest(["F02-COMMIT", payload])

def receipt_for(i, after, head):
    return Receipt(i.ordinal, i.manifest, i.identity, i.prior_head, after, head)

def receipt_bytes(payload, head):
    return (canonical({"schema":SCHEMA, "scope":SCOPE, "payload":payload, "head":head})
            + "\n").encode("ascii")

def parse_canonical(text):
    require(type(text) is str, "non-text evidence")
    try:
        data = json.loads(text)
        require(canonical(data) == text, "noncanonical evidence")
    except (ValueError, TypeError, RecursionError) as exc:
        raise Hold("invalid evidence encoding") from exc
    return data

def private_dir(path):
    st = path.lstat()
    require(stat.S_ISDIR(st.st_mode) and st.st_uid == os.getuid() and st.st_mode & 0o077 == 0,
            "directory not private or symlinked")

def private_file(path):
    st = path.lstat()
    require(stat.S_ISREG(st.st_mode) and st.st_uid == os.getuid()
            and st.st_mode & 0o077 == 0 and st.st_nlink == 1,
            "file not private regular single-link evidence")

def fsync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)

def layout(root):
    private_dir(root)
    require(set(p.name for p in root.iterdir()) == {DB, RECEIPTS},
            "unexpected/missing journal artifact (including SQLite sidecars)")
    private_file(root / DB)
    require((root/DB).stat().st_size <= MAX_DB_BYTES, "journal file exceeds development bound")
    private_dir(root / RECEIPTS)
    require(len(list((root / RECEIPTS).iterdir())) <= MAX_STEPS, "too many detached receipts")

def connect(root, mode):
    # No SQLite auto-create on reopen. Read-only inspection never repairs a hot journal.
    # Immutable read-only mode prevents creating SQLite journal/shm sidecars.
    # Only quiescent, single-owner evidence is supported; layout rejects any sidecars.
    suffix = "?mode=ro&immutable=1" if mode == "ro" else "?mode=rw"
    conn = sqlite3.connect((root / DB).as_uri() + suffix, uri=True,
                           isolation_level=None, timeout=0.0)
    try:
        conn.execute("PRAGMA trusted_schema=OFF")
        require(conn.execute("PRAGMA trusted_schema").fetchone() == (0,),
                "trusted schema policy not set")
        if mode == "ro":
            conn.execute("PRAGMA query_only=ON")
            require(conn.execute("PRAGMA query_only").fetchone() == (1,),
                    "read-only policy not set")
        else:
            require(conn.execute("PRAGMA journal_mode=DELETE").fetchone() == ("delete",),
                    "unexpected journal mode")
            conn.execute("PRAGMA synchronous=EXTRA")
            pages = MAX_DB_BYTES // conn.execute("PRAGMA page_size").fetchone()[0]
            require(conn.execute(f"PRAGMA max_page_count={pages}").fetchone() == (pages,),
                    "SQLite page bound not set")
            require(conn.execute("PRAGMA synchronous").fetchone() == (3,), "sync policy not set")
        return conn
    except BaseException:
        conn.close()
        raise

@contextmanager
def tx(conn):
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
        conn.execute("COMMIT")
    except BaseException:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise

def verify_schema(conn, m):
    require(conn.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "SQLite integrity failure")
    require(conn.execute("PRAGMA application_id").fetchone() == (APP_ID,), "foreign application id")
    require(conn.execute("PRAGMA user_version").fetchone() == (1,), "foreign schema version")
    require(conn.execute("PRAGMA journal_mode").fetchone() == ("delete",), "foreign journal mode")
    objects = conn.execute("SELECT type,name,sql FROM sqlite_master ORDER BY name").fetchall()
    # SQLite's own UNIQUE autoindex is the only allowed implicit object.
    tables = {name: sql for kind,name,sql in objects if kind == "table"}
    other = [(kind,name,sql) for kind,name,sql in objects if kind != "table"]
    require(tables == EXPECTED_SCHEMA and other == [("index","sqlite_autoindex_experience_1",None)],
            "foreign schema objects")
    require(conn.execute("SELECT singleton,manifest FROM metadata").fetchall()
            == [(1,canonical(m))], "manifest mismatch")

def check_pending(conn):
    rows = conn.execute("SELECT singleton,intent FROM pending").fetchall()
    require(len(rows) <= 1 and (not rows or rows[0][0] == 1), "invalid pending rows")
    return rows[0][1] if rows else None

def verify_prefix(conn, root, m):
    """Check all records and detached local receipts; no repairs or learner release."""
    verify_schema(conn, m)
    rows = conn.execute("SELECT ordinal,payload,head FROM experience ORDER BY ordinal").fetchall()
    require(len(rows) <= MAX_STEPS, "step ceiling exceeded")
    prior = genesis(m)
    receipts = []
    expected_names = set()
    for ordinal,(n,text,head) in enumerate(rows,1):
        require(type(n) is int and n == ordinal and is_hex(head), "invalid row order or head")
        payload = parse_canonical(text)
        require(type(payload) is dict and set(payload) == {"intent","after"}, "invalid record shape")
        actual = payload["intent"]
        require(type(actual) is dict, "invalid intent shape")
        i = make_intent(m, ordinal, prior, actual.get("action"), actual.get("before"))
        require(canonical(actual) == canonical(i.data()), "intent identity or chain mismatch")
        expected, expected_head = make_record(i,payload["after"])
        require(canonical(expected) == text and head == expected_head, "payload or head mismatch")
        name = f"{ordinal:04d}.json"
        p = root / RECEIPTS / name
        private_file(p)
        require(p.stat().st_size <= MAX_RECEIPT_BYTES, "receipt exceeds development bound")
        require(p.read_bytes() == receipt_bytes(payload,head), "detached receipt mismatch")
        expected_names.add(name)
        receipts.append(receipt_for(i,payload["after"],head))
        prior = head
    require(set(p.name for p in (root / RECEIPTS).iterdir()) == expected_names,
            "unexpected/missing detached receipt")
    return prior, tuple(receipts)

def audit(root, session, *, expected_head=None):
    """Strictly read-only, forensic inspection; never opens a writer or releases learning.

    A caller-provided expected head can detect rollback relative to that anchor.
    No independent latest-head authority exists in F02.
    """
    try:
        m = manifest(session)
        require(expected_head is None or is_hex(expected_head), "invalid local anchor")
        root = Path(root).absolute()
        layout(root)
        with closing(connect(root, "ro")) as conn:
            conn.execute("BEGIN")
            verify_schema(conn,m)
            if check_pending(conn) is not None:
                # Any ambiguous commit or abandoned intent is HOLD, including a complete receipt.
                raise Hold("unresolved durable intent; no automatic recovery")
            head, records = verify_prefix(conn,root,m)
            require(expected_head is None or expected_head == head, "external expected-head mismatch")
            conn.execute("ROLLBACK")
        layout(root)
        return Audit("VERIFIED-LOCAL-SYNTHETIC", "", head, records)
    except (Hold,OSError,sqlite3.Error,ValueError,TypeError,RecursionError) as exc:
        return Audit("HOLD",str(exc))

def _checkpoint(label):
    """Internal no-op; tests patch this function for deterministic fault injection."""

def write_receipt(path, data):
    require(len(data) <= MAX_RECEIPT_BYTES, "receipt exceeds development bound")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        _checkpoint("receipt-created")
        view = memoryview(data)
        while view:
            written = os.write(fd, view)
            require(written > 0, "short receipt write")
            view = view[written:]
        _checkpoint("receipt-written-before-sync")
        os.fsync(fd)
    finally:
        os.close(fd)
    fsync_dir(path.parent)

class SyntheticJournal:
    """Fresh, single-owner writer only. No resume/open-existing write method."""
    def __init__(self):
        raise Hold("use create() for a fresh synthetic journal")

    @classmethod
    def create(cls, root, session):
        m = manifest(session)
        root = Path(root).absolute()
        private_dir(root.parent)
        # Exclusive fresh root; never overwrite or adopt pre-existing evidence.
        root.mkdir(mode=0o700)
        conn = None
        try:
            fsync_dir(root.parent)
            (root / RECEIPTS).mkdir(mode=0o700)
            fd = os.open(root/DB, os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW, 0o600)
            os.close(fd)
            fsync_dir(root)
            conn = connect(root,"rw")
            with tx(conn):
                conn.execute(f"PRAGMA application_id={APP_ID}")
                conn.execute("PRAGMA user_version=1")
                for sql in SCHEMA_SQL:
                    conn.execute(sql)
                conn.execute("INSERT INTO metadata VALUES(1,?)",(canonical(m),))
            fsync_dir(root)
            require(audit(root,session,expected_head=genesis(m)).status == "VERIFIED-LOCAL-SYNTHETIC",
                    "initial journal not independently readable")
            self = object.__new__(cls)
            self._root, self._m, self._conn = root,m,conn
            self._head, self._ordinal, self._pending = genesis(m),0,None
            self._owner = (os.getpid(),threading.get_ident())
            self._held = False
            self._closed = False
            return self
        except BaseException:
            if conn is not None:
                conn.close()
            # Preserve incomplete creation; do not delete any evidence.
            raise

    def _active(self):
        require(not self._held and not self._closed, "writer held or closed")
        require(self._owner == (os.getpid(),threading.get_ident()), "foreign writer owner")

    def _poison(self):
        self._held = True

    def prepare(self, action, before):
        try:
            self._active()
            require(self._pending is None and self._ordinal < MAX_STEPS,"pending intent or step ceiling")
            i = make_intent(self._m,self._ordinal+1,self._head,action,before)
            result = audit(self._root,self._m["session"],expected_head=self._head)
            require(result.status == "VERIFIED-LOCAL-SYNTHETIC" and len(result.records) == self._ordinal,
                    "prior journal not verified")
            with tx(self._conn):
                require(check_pending(self._conn) is None,"pending already exists")
                self._conn.execute("INSERT INTO pending VALUES(1,?)",(canonical(i.data()),))
                _checkpoint("intent-before-commit")
            _checkpoint("intent-after-commit")
            self._pending = i
            return i
        except BaseException:
            self._poison()
            raise

    def confirm(self, intent, after):
        try:
            self._active()
            require(type(intent) is Intent and self._pending is not None
                    and canonical(intent.data()) == canonical(self._pending.data()), "wrong or absent intent")
            payload,head = make_record(intent,after)
            layout(self._root)
            with tx(self._conn):
                prior,records = verify_prefix(self._conn,self._root,self._m)
                require(prior == self._head and len(records) == self._ordinal
                        and check_pending(self._conn) == canonical(intent.data()), "pending or prefix mismatch")
                self._conn.execute("INSERT INTO experience VALUES(?,?,?)",
                                   (intent.ordinal,canonical(payload),head))
                _checkpoint("experience-before-commit")
            # Pending remains durable across the separate DB/receipt boundary.
            _checkpoint("experience-after-commit")
            write_receipt(self._root/RECEIPTS/f"{intent.ordinal:04d}.json",receipt_bytes(payload,head))
            _checkpoint("receipt-after-sync")
            with tx(self._conn):
                require(check_pending(self._conn) == canonical(intent.data()),"pending changed")
                verified, records = verify_prefix(self._conn,self._root,self._m)
                require(verified == head and len(records) == self._ordinal+1,"commit not verifiable")
                self._conn.execute("DELETE FROM pending WHERE singleton=1")
                _checkpoint("finalize-before-commit")
            _checkpoint("finalize-after-commit")
            result = audit(self._root,self._m["session"],expected_head=head)
            require(result.status == "VERIFIED-LOCAL-SYNTHETIC" and len(result.records) == self._ordinal+1,
                    "final audit failed")
            _checkpoint("before-return")
            self._head,self._ordinal,self._pending = head,self._ordinal+1,None
            return receipt_for(intent,after,head)
        except BaseException:
            self._poison()
            raise

    def interrupt(self):
        self._poison() # No further mutation; already durable pending is preserved.

    def close(self):
        if not self._closed:
            self._held = True
            self._closed = True
            self._conn.close()

    def __enter__(self):
        self._active()
        return self

    def __exit__(self,*args):
        self.close()

if __name__ == "__main__":
    try:
        launch()
    except Hold as exc:
        print(str(exc),file=sys.stderr)
        raise SystemExit(2)
