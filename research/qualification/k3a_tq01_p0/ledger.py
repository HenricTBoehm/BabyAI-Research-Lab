"""Bounded, exclusive synthetic file ledger. Reopening is inspection-only."""

import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat

from .contract import Deadlines, Science


LIMIT = 16 * 1024
MAX_RECORDS = 16
SUCCESSORS = {
    None: {"prepared"},
    "prepared": {"open"},
    "open": {"started", "stop", "hold"},
    "started": {"stop", "hold"},
    "stop": {"stop", "hold", "candidate"},
    "hold": {"stop", "candidate"},
    "candidate": {"closed", "hold"},
    "closed": {"hold"},
}


class LedgerError(RuntimeError):
    pass


def canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


class Ledger:
    """Keep immutable records and incomplete prefixes. No repair or retry."""

    def __init__(self, path: Path, *, initialize: bool = False, fault=None):
        self.fd = None
        self.writable = False
        self.records = []
        self.problem = None
        self.fault = fault
        try:
            if initialize:
                path.mkdir(mode=0o700)  # synthetic fixture only; never initialize an existing path
            self.fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            info = os.fstat(self.fd)
            if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
                raise LedgerError("ledger directory is not private")
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if initialize:
                self.writable = True
                self.append("prepared", {"version": 1})
                parent = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
                try:
                    os.fsync(parent)
                finally:
                    os.close(parent)
            else:
                self._read()
        except (OSError, LedgerError, ValueError, TypeError, KeyError, RecursionError) as error:
            self.problem = str(error)
            self.writable = False
            self.close()

    def close(self):
        self.writable = False
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None

    def _record(self, kind, body):
        previous = self.records[-1] if self.records else None
        previous_kind = previous["kind"] if previous else None
        if kind not in SUCCESSORS[previous_kind]:
            raise LedgerError("invalid ledger transition")
        if not isinstance(body, dict):
            raise LedgerError("invalid record body")
        binding = previous["binding"] if previous else None
        opening = self.records[1]["body"] if len(self.records) >= 2 else None
        if kind == "prepared" and body != {"version": 1}:
            raise LedgerError("unsupported ledger version")
        if kind == "open":
            t0 = body["admission"]["t0"]
            if (type(t0) is not int or t0 < 0 or body["fallback"] != Deadlines(t0).fallback
                    or body["total"] != Deadlines(t0).total):
                raise LedgerError("contradictory absolute deadlines")
            binding = digest(body)
        if kind not in {"prepared", "open"} and body.get("binding") != binding:
            raise LedgerError("contradictory session or domain binding")
        if kind == "started" and body["birth"]["domain"] != opening["admission"]["domain"]:
            raise LedgerError("contradictory birth binding")
        if kind == "stop":
            receipt = body["receipt"]
            if not isinstance(receipt["reason"], str):
                raise LedgerError("invalid stop reason")
            if body["verified"] is True:
                deadlines = Deadlines(opening["admission"]["t0"])
                if (receipt["domain"] != opening["admission"]["domain"]
                        or body["cleanup"] != deadlines.cleanup(receipt["trigger"])):
                    raise LedgerError("contradictory stop binding")
            elif body["verified"] is not False or body["cleanup"] is not None:
                raise LedgerError("invalid stop verification")
        if kind == "candidate":
            proof = body["closure"]
            domain = opening["admission"]["domain"]
            if canonical(proof["before"]) != canonical(domain) or canonical(proof["after"]) != canonical(domain):
                raise LedgerError("contradictory closure domain")
        if kind == "closed":
            stop = next((entry["body"] for entry in reversed(self.records)
                         if entry["kind"] == "stop"), None)
            if (body.get("candidate") != previous["sha256"] or stop is None
                    or stop["verified"] is not True
                    or body["confirmed"] < previous["body"]["closure"]["observed"]
                    or body["late"] is not (body["confirmed"] >= stop["cleanup"])
                    or body["science"] not in (Science.PASS, Science.FAIL)
                    or (body["science"] == Science.PASS
                        and (body["late"] or stop["receipt"]["reason"] != "normal"
                             or any(entry["kind"] == "hold" for entry in self.records)))):
                raise LedgerError("contradictory closure decision")
        payload = {
            "sequence": len(self.records),
            "previous": previous["sha256"] if previous else None,
            "kind": kind, "binding": binding,
            "size": len(canonical(body)), "body": body,
        }
        return {**payload, "sha256": digest(payload)}

    def append(self, kind, body) -> str:
        if not self.writable:
            raise LedgerError("ledger is closed for writes")
        try:
            record = self._record(kind, body)
            data = canonical(record)
            if len(data) > LIMIT or len(self.records) >= MAX_RECORDS:
                raise LedgerError("synthetic ledger budget exceeded")
            fd = os.open(f"{len(self.records):04d}.json",
                         os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o600, dir_fd=self.fd)
            with os.fdopen(fd, "wb", buffering=0) as stream:
                if self.fault:
                    self.fault(kind, "before_write", stream, data)
                if stream.write(data) != len(data):
                    raise LedgerError("short ledger write")
                os.fsync(stream.fileno())
                if self.fault:
                    self.fault(kind, "after_file_sync", stream, data)
            os.fsync(self.fd)
            if self.fault:
                self.fault(kind, "after_directory_sync", None, data)
        except (OSError, LedgerError, ValueError, TypeError, KeyError, RecursionError) as error:
            self.writable = False
            self.problem = str(error)
            raise LedgerError(self.problem) from error
        self.records.append(record)
        return record["sha256"]

    def _read(self):
        names = sorted(os.listdir(self.fd))
        if not 0 < len(names) <= MAX_RECORDS or names != [
            f"{index:04d}.json" for index in range(len(names))
        ]:
            raise LedgerError("missing or unexpected ledger records")
        for name in names:
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self.fd)
            with os.fdopen(fd, "rb") as stream:
                info = os.fstat(fd)
                if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                        or stat.S_IMODE(info.st_mode) != 0o600 or info.st_nlink != 1
                        or not 0 < info.st_size <= LIMIT):
                    raise LedgerError("invalid ledger file")
                data = stream.read(LIMIT + 1)
            record = json.loads(data)
            if not isinstance(record, dict):
                raise LedgerError("invalid ledger record")
            expected = self._record(record["kind"], record["body"])
            if data != canonical(expected):
                raise LedgerError("noncanonical or corrupt ledger record")
            self.records.append(expected)
