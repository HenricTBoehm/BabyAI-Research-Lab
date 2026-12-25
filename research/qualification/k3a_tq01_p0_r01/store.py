"""Append-only nonvolatile interlock candidate and P0 evidence framing."""

import json
import os
import stat
from dataclasses import asdict
from enum import StrEnum

from ..k3a_tq01_p0.contract import Admission, Cgroup, ClosureReceipt, Denied, Domain, Session
from ..k3a_tq01_p0.ledger import MAX_RECORDS as P0_MAX_RECORDS
from ..k3a_tq01_p0.ledger import Ledger, LedgerError, canonical, digest
from ..k3a_tq01_p0.state import valid_admission
from .linux import DIR, READ
from .systemd import validate_domain


MAX_RECORD = 16 * 1024
MAX_RECORDS = 128
MAX_BYTES = 256 * 1024
ERRORS = (OSError, LedgerError, ValueError, TypeError, KeyError, RecursionError)


class Status(StrEnum):
    MISSING = "MISSING"
    DAMAGED = "DAMAGED_OR_UNAVAILABLE"
    CLOSED = "CLOSED"
    RUNNING = "RUNNING"
    INCOMPLETE = "INCOMPLETE"


class RunLedger(Ledger):
    """Use the P0 record rules with R01 durability; never recover a live grant."""

    def __init__(self, store, admission, *, writable=False):
        self.store = store
        self.admission = admission
        self.writable = writable
        self.records = []
        self.records.append(self._record("prepared", {"version": 1}))

    def append(self, kind, body):
        if not self.writable or self.store.live is not self:
            raise LedgerError("no live writer capability")
        try:
            if len(self.records) >= P0_MAX_RECORDS:
                raise LedgerError("P0 evidence record limit reached")
            if kind == "open" and canonical(body["admission"]) != canonical(asdict(self.admission)):
                raise LedgerError("OPEN differs from the grant")
            record = self._record(kind, body)
            self.store._append("evidence", record)
        except ERRORS as error:
            self.store._disable()
            raise LedgerError(str(error)) from error
        self.records.append(record)
        self.store.status = Status.RUNNING if kind in ("open", "started") else Status.INCOMPLETE
        return record["sha256"]

    def completion(self):
        closed = self.records[-1]
        if closed["kind"] != "closed":
            raise LedgerError("missing closure decision")
        return ClosureReceipt(closed["binding"], closed["sha256"], closed["body"]["confirmed"])

    def complete(self, released):
        if (not self.writable or self.store.live is not self
                or not isinstance(released, ClosureReceipt) or released != self.completion()):
            raise LedgerError("missing live closure decision")
        # Called by Candidate only after retention release was acknowledged.
        self.store._append("complete", {"release": asdict(released)})
        self.writable = False
        self.store.live = None
        self.store.status = Status.CLOSED

    def close(self):
        self.writable = False


class Interlock:
    """Caller supplies POSIX IO, flock, trusted parent and an owner verifier.

    owner(operation, head, admission, proof) must authenticate the decision
    and match an external head anchor; it must not infer it from this log.
    No owner operation is called on recovery.
    """

    NAME = "interlock"

    def __init__(self, io, lock, parent, uid, owner):
        self.io = io
        self.lock = lock
        self.parent = parent
        self.uid = uid
        self.owner = owner
        self.fd = None
        self.live = None
        self.status = Status.MISSING
        self.problem = None
        self.head = None
        self.count = 0
        self.used = 0
        self.tokens = set()
        self.runs = set()

    @classmethod
    def inspect(cls, io, lock, parent, uid, owner):
        store = cls(io, lock, parent, uid, owner)
        try:
            store._open()
            store._recover()
        except ERRORS as error:
            store._failed_open(error)
        return store

    @classmethod
    def initialize(cls, io, lock, parent, uid, owner, proof):
        store = cls(io, lock, parent, uid, owner)
        if owner("initialize", None, None, proof) is not True:
            raise Denied("initialization requires an explicit owner decision")
        try:
            store._parent()
            io.mkdir(cls.NAME, 0o700, dir_fd=parent)
            store._open()
            if io.listdir(store.fd):
                raise LedgerError("initial store is not empty")
            store._append("initialize", {"version": 1})
            store._sync(parent)
            store._verify_location()
            store.status = Status.CLOSED
            return store
        except ERRORS as error:
            store._failed_open(error)
            raise LedgerError("initialization not acknowledged; preserve all bytes") from error

    def _parent(self):
        info = self.io.fstat(self.parent)
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != self.uid or stat.S_IMODE(info.st_mode) != 0o700:
            raise LedgerError("untrusted private parent directory")
        return info

    def _open(self):
        parent = self._parent()
        self.fd = self.io.open(self.NAME, DIR, dir_fd=self.parent)
        info = self.io.fstat(self.fd)
        if info.st_dev != parent.st_dev or info.st_uid != self.uid or stat.S_IMODE(info.st_mode) != 0o700:
            raise LedgerError("untrusted interlock directory")
        if self.lock(self.fd) is not None:  # Python flock: exclusive and nonblocking
            raise LedgerError("invalid interlock lock acknowledgement")
        self._verify_location()

    def _sync(self, fd):
        if self.io.fsync(fd) is not None:
            raise LedgerError("invalid interlock sync acknowledgement")

    def _verify_location(self):
        actual = self.io.stat(self.NAME, dir_fd=self.parent, follow_symlinks=False)
        held = self.io.fstat(self.fd)
        if (not stat.S_ISDIR(actual.st_mode) or (actual.st_dev, actual.st_ino) != (held.st_dev, held.st_ino)
                or actual.st_uid != self.uid or stat.S_IMODE(actual.st_mode) != 0o700):
            raise LedgerError("interlock directory was replaced")

    def _disable(self):
        self.status = Status.DAMAGED
        if self.live is not None:
            self.live.close()
            self.live = None

    def _failed_open(self, error):
        missing = isinstance(error, FileNotFoundError) and self.fd is None and not self.count
        try:
            self.close()
        except OSError:
            missing = False  # Never retry close on Linux; the descriptor may already be gone.
        self.status = Status.MISSING if missing else Status.DAMAGED
        self.problem = str(error)

    def close(self):
        if self.live is not None:
            self.live.close()
            self.live = None
            self.status = Status.INCOMPLETE
        if self.fd is not None:
            fd, self.fd = self.fd, None
            self.io.close(fd)

    def _read(self, name):
        fd = self.io.open(name, READ, dir_fd=self.fd)
        try:
            info = self.io.fstat(fd)
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != self.uid or info.st_nlink != 1
                    or info.st_dev != self.io.fstat(self.fd).st_dev
                    or stat.S_IMODE(info.st_mode) != 0o600 or not 0 < info.st_size <= MAX_RECORD):
                raise LedgerError("invalid interlock file")
            data = self.io.read(fd, MAX_RECORD + 1)
            if len(data) != info.st_size or self.io.read(fd, 1) != b"":
                raise LedgerError("incomplete or changing interlock record")
            return data
        finally:
            self.io.close(fd)

    def _encoded(self, kind, body):
        record = {"sequence": self.count, "previous": self.head, "kind": kind,
                  "size": len(canonical(body)), "body": body}
        head = digest(record)
        return canonical({**record, "sha256": head}), head

    def _accept(self, data, head):
        self.count += 1
        self.head = head
        self.used += len(data)

    def _names(self):
        return [f"{i:04d}.json" for i in range(self.count)]

    def _append(self, kind, body):
        try:
            if self.fd is None or self.status == Status.DAMAGED:
                raise LedgerError("unavailable interlock")
            self._verify_location()
            if sorted(self.io.listdir(self.fd)) != self._names():
                raise LedgerError("interlock inventory changed")
            data, head = self._encoded(kind, body)
            if (self.count >= MAX_RECORDS or len(data) > MAX_RECORD
                    or self.used + len(data) > MAX_BYTES):
                raise LedgerError("interlock budget exceeded")
            name = f"{self.count:04d}.json"
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC
            fd = self.io.open(name, flags, 0o600, dir_fd=self.fd)
            try:
                count = self.io.write(fd, data)
                if type(count) is not int or count != len(data):
                    raise LedgerError("short interlock write")
                self._sync(fd)
            finally:
                self.io.close(fd)
            self._sync(self.fd)
            if self._read(name) != data:
                raise LedgerError("invalid post-sync readback")
            self._verify_location()
            self._accept(data, head)
        except ERRORS as error:
            self._disable()
            self.problem = str(error)
            raise LedgerError(self.problem) from error

    def grant(self, admission, *, expected_head, proof):
        if (self.fd is None or self.status != Status.CLOSED or self.live is not None
                or self.head is None or expected_head != self.head or not valid_admission(admission)):
            raise Denied("interlock closed to this grant")
        validate_domain(admission.domain)
        try:
            # Compare the live log again before issuing a capability. This
            # reader borrows the already locked descriptor without closing it.
            check = Interlock(self.io, self.lock, self.parent, self.uid, self.owner)
            check.fd = self.fd
            check._recover()
            if (check.status != Status.CLOSED or check.head != self.head
                    or check.count != self.count or check.used != self.used):
                raise LedgerError("history changed before grant")
        except ERRORS as error:
            self._disable()
            raise LedgerError(str(error)) from error
        body = asdict(admission)
        self._fresh(body)
        if self.owner("grant", expected_head, admission, proof) is not True:
            raise Denied("owner did not authorize this grant and history head")
        self._append("grant", body)
        self._consume(body)
        self.live = RunLedger(self, admission, writable=True)
        self.status = Status.INCOMPLETE
        return self.live

    def _fresh(self, body):
        token, run = body["token"], body["domain"]["session"]["run"]
        if (not isinstance(token, str) or not token or not isinstance(run, str) or not run
                or token in self.tokens or run in self.runs):
            raise Denied("missing or reused token/run")

    def _consume(self, body):
        self.tokens.add(body["token"])
        self.runs.add(body["domain"]["session"]["run"])

    def _checked_grant(self, body):
        domain = dict(body["domain"])
        domain["session"] = Session(**domain["session"])
        domain["objects"] = tuple(Cgroup(**group) for group in domain["objects"])
        grant = Admission(**{**body, "domain": Domain(**domain)})
        if not valid_admission(grant) or canonical(asdict(grant)) != canonical(body):
            raise LedgerError("invalid persisted grant")
        try:
            validate_domain(grant.domain)
            self._fresh(body)
        except Denied as error:
            raise LedgerError(str(error)) from error
        return grant

    def _recover(self):
        names = sorted(self.io.listdir(self.fd))
        if not 0 < len(names) <= MAX_RECORDS or names != [f"{i:04d}.json" for i in range(len(names))]:
            raise LedgerError("missing or unexpected interlock records")
        run = None
        for name in names:
            data = self._read(name)
            frame = json.loads(data)
            kind, body = frame["kind"], frame["body"]
            expected, head = self._encoded(kind, body)
            if data != expected or self.used + len(data) > MAX_BYTES:
                raise LedgerError("corrupt interlock chain")
            if self.count == 0 and kind == "initialize" and body == {"version": 1}:
                self.status = Status.CLOSED
            elif kind == "grant" and self.status == Status.CLOSED:
                admission = self._checked_grant(body)
                self._consume(body)
                run = RunLedger(self, admission)
                self.status = Status.INCOMPLETE
            elif kind == "evidence" and run is not None:
                if len(run.records) >= P0_MAX_RECORDS:
                    raise LedgerError("P0 evidence record limit reached")
                checked = run._record(body["kind"], body["body"])
                if (canonical(checked) != canonical(body)
                        or (body["kind"] == "open" and canonical(body["body"]["admission"])
                            != canonical(asdict(run.admission)))):
                    raise LedgerError("contradictory session evidence")
                run.records.append(checked)
            elif kind == "complete" and run is not None and body == {"release": asdict(run.completion())}:
                run = None
                self.status = Status.CLOSED
            else:
                raise LedgerError("invalid interlock transition")
            self._accept(data, head)
        self._verify_location()
