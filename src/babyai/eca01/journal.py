"""Transaction-bound journal and separate fail-closed receipt (Linux/POSIX)."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


class IntegrityError(RuntimeError):
    pass


def write_receipt(path, receipt):
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".receipt-")
    try:
        with os.fdopen(fd, "w") as stream:
            stream.write(canonical(receipt))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


class Journal:
    def __init__(self, db, receipt, manifest):
        self.db_path, self.receipt = Path(db).resolve(), Path(receipt).resolve()
        lock_path = Path(str(self.db_path)+".lock")
        reserved = {self.db_path, lock_path, Path(str(self.db_path)+"-journal"),
                    Path(str(self.db_path)+"-wal"), Path(str(self.db_path)+"-shm")}
        if self.receipt in reserved:
            raise ValueError("Receipt must be separate from database files")
        self.config = digest(manifest)
        self.connection = None
        self.poisoned = False
        self.lock = lock_path.open("a")
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            exists = self.db_path.exists()
            if exists != self.receipt.exists():
                raise IntegrityError("Database/receipt missing; reconciliation required")
            self.connection = sqlite3.connect(self.db_path)
            self.connection.execute("PRAGMA synchronous=FULL")
            if not exists:
                with self.connection:
                    self.connection.execute("CREATE TABLE meta (id INTEGER PRIMARY KEY CHECK(id=1), manifest TEXT NOT NULL, count INTEGER NOT NULL, head TEXT NOT NULL)")
                    self.connection.execute("CREATE TABLE events (step INTEGER PRIMARY KEY, payload TEXT NOT NULL, head TEXT NOT NULL)")
                    self.connection.execute("INSERT INTO meta VALUES (1,?,?,?)",
                                            (canonical(manifest), 0, self.config))
                write_receipt(self.receipt, self._receipt(0, self.config))
            self.events = self._verify(manifest)
            self.count = len(self.events)
            self.head = self._meta()[2]
        except BaseException:
            self.close()
            raise

    def _receipt(self, count, head):
        return {"config": self.config, "count": count, "head": head}

    def _meta(self):
        rows = self.connection.execute("SELECT manifest,count,head FROM meta").fetchall()
        if len(rows) != 1:
            raise IntegrityError("Invalid metadata")
        return rows[0]

    def _verify(self, manifest):
        saved, count, head = self._meta()
        if saved != canonical(manifest):
            raise IntegrityError("Manifest mismatch")
        if json.loads(self.receipt.read_text()) != self._receipt(count, head):
            raise IntegrityError("Receipt mismatch; reconciliation required")
        previous, events = self.config, []
        for step, payload, event_head in self.connection.execute(
                "SELECT step,payload,head FROM events ORDER BY step"):
            event = json.loads(payload)
            if step != len(events)+1 or event_head != digest([previous, step, event]):
                raise IntegrityError("Journal gap or mutation")
            events.append(event)
            previous = event_head
        if count != len(events) or head != previous:
            raise IntegrityError("Journal count/head mismatch")
        return events

    def append(self, event):
        if self.poisoned:
            raise IntegrityError("Journal halted; reconciliation required")
        step = self.count + 1
        head = digest([self.head, step, event])
        try:
            with self.connection:
                cursor = self.connection.execute(
                    "UPDATE meta SET count=?,head=? WHERE id=1 AND count=? AND head=?",
                    (step, head, self.count, self.head))
                if cursor.rowcount != 1:
                    raise IntegrityError("Stale journal head")
                self.connection.execute("INSERT INTO events VALUES (?,?,?)",
                                        (step, canonical(event), head))
            # If this fails, the DB may already contain the new event.
            write_receipt(self.receipt, self._receipt(step, head))
        except BaseException:
            self.poisoned = True
            raise
        self.events.append(json.loads(canonical(event)))
        self.count, self.head = step, head

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None
        self.lock.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
