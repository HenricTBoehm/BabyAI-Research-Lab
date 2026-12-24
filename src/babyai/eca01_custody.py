"""Offline external witness protocol and fail-closed journal adapter (Linux).

The custodian owns the store and Unix socket. The operator pins the store ID
and server UID via a separately authenticated handoff. No reset or import API.
"""
import argparse
from contextlib import closing
import fcntl
import json
import os
from pathlib import Path
import re
import socket
import sqlite3
import struct
import subprocess
import sys
import uuid

from .eca01.journal import Journal, IntegrityError, canonical, digest, write_receipt

SCHEMA = "eca01-custody-v1"
MAX_MESSAGE = 16384
HEX = re.compile(r"[0-9a-f]{64}")
STREAM = re.compile(r"[A-Za-z0-9_.:-]{1,200}")


def require(ok, message):
    if not ok:
        raise IntegrityError(message)


def fsync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def state(config, count, head):
    require(isinstance(config, str) and HEX.fullmatch(config) is not None
            and type(count) is int and count >= 0
            and isinstance(head, str) and HEX.fullmatch(head) is not None,
            "Invalid anchor state")
    return {"config": config, "count": count, "head": head}


class WitnessStore:
    """Trusted-side store. Only append/CAS, exact latest state, and enrollment."""
    def __init__(self, path, *, create=False):
        self.path = Path(path)
        if create:
            fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            os.close(fd)
            with closing(sqlite3.connect(self.path)) as conn, conn:
                conn.execute("PRAGMA synchronous=FULL")
                conn.execute("CREATE TABLE identity (id TEXT NOT NULL)")
                conn.execute("INSERT INTO identity VALUES (?)", (uuid.uuid4().hex,))
                conn.execute("CREATE TABLE streams (stream TEXT PRIMARY KEY, config TEXT NOT NULL, count INTEGER NOT NULL, head TEXT NOT NULL, anchor TEXT NOT NULL)")
                conn.execute("CREATE TABLE anchors (stream TEXT NOT NULL, count INTEGER NOT NULL, config TEXT NOT NULL, head TEXT NOT NULL, previous TEXT, anchor TEXT NOT NULL, PRIMARY KEY(stream,count))")
            fsync_dir(self.path.parent)
        require(self.path.is_file() and not self.path.is_symlink(), "Witness store missing or unsafe")
        with self._connect() as conn:
            rows = conn.execute("SELECT id FROM identity").fetchall()
            require(len(rows) == 1, "Invalid witness identity")
            self.store_id = rows[0][0]
            require(re.fullmatch(r"[0-9a-f]{32}", self.store_id) is not None, "Invalid witness ID")

    def _connect(self):
        # SQLite connection as context manager does not close; closing does.
        conn = sqlite3.connect(self.path.resolve().as_uri()+"?mode=rw", uri=True)
        conn.execute("PRAGMA synchronous=FULL")
        return closing(conn)

    def _latest(self, conn, stream):
        row = conn.execute("SELECT config,count,head,anchor FROM streams WHERE stream=?", (stream,)).fetchone()
        if row is None:
            return None
        config, count, head, anchor = row
        last = conn.execute("SELECT config,head,previous,anchor FROM anchors WHERE stream=? AND count=?", (stream,count)).fetchone()
        require(last is not None and last[:2] == (config,head) and last[3] == anchor
                and anchor == digest([self.store_id, stream, config,count,head,last[2]]),
                "Witness metadata mismatch")
        return state(config,count,head), anchor

    def request(self, req):
        require(isinstance(req, dict) and req.get("store_id") == self.store_id, "Witness identity mismatch")
        stream, op = req.get("stream"), req.get("op")
        require(isinstance(stream,str) and STREAM.fullmatch(stream) is not None, "Invalid stream")
        fields = {"store_id","stream","op"}
        require(op in ("head","enroll","advance"), "Unknown witness operation")
        require(set(req) == fields | ({"next"} if op == "enroll" else {"prior","next"} if op == "advance" else set()), "Invalid request fields")
        with self._connect() as conn, conn:
            conn.execute("BEGIN IMMEDIATE")
            require(conn.execute("SELECT id FROM identity").fetchall() == [(self.store_id,)], "Witness store identity changed")
            latest = self._latest(conn,stream)
            if op == "head":
                return None if latest is None else latest[0]
            nxt = state(**req["next"])
            if op == "enroll":
                require(latest is None and nxt["count"] == 0 and nxt["head"] == nxt["config"], "Stream already enrolled or invalid genesis")
                previous = None
            else:
                prior = state(**req["prior"])
                require(latest is not None and latest[0] == prior, "Stale witness head")
                require(nxt["config"] == prior["config"] and nxt["count"] == prior["count"]+1
                        and nxt["head"] != prior["head"], "Nonmonotone transition")
                previous = latest[1]
            anchor = digest([self.store_id,stream,nxt["config"],nxt["count"],nxt["head"],previous])
            conn.execute("INSERT INTO anchors VALUES (?,?,?,?,?,?)",
                         (stream,nxt["count"],nxt["config"],nxt["head"],previous,anchor))
            if op == "enroll":
                conn.execute("INSERT INTO streams VALUES (?,?,?,?,?)",
                             (stream,nxt["config"],nxt["count"],nxt["head"],anchor))
            else:
                conn.execute("UPDATE streams SET count=?,head=?,anchor=? WHERE stream=?",
                             (nxt["count"],nxt["head"],anchor,stream))
            return nxt  # context exits (durable commit) before response

    def audit(self, stream):
        """Trusted-side complete chain inspection, no repair."""
        with self._connect() as conn:
            conn.execute("BEGIN")
            latest = self._latest(conn,stream)
            require(latest is not None,"Unknown stream")
            previous = None
            config = latest[0]["config"]
            count = -1
            for n,c,h,p,a in conn.execute("SELECT count,config,head,previous,anchor FROM anchors WHERE stream=? ORDER BY count",(stream,)):
                require(n == count+1 and c == config and p == previous
                        and a == digest([self.store_id,stream,c,n,h,p])
                        and (n != 0 or h == c), "Broken witness history")
                count, previous = n,a
            require(count == latest[0]["count"] and previous == latest[1],"Witness tail mismatch")
            return latest[0]


def peer_uid(conn):
    return struct.unpack("3i", conn.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,struct.calcsize("3i")))[1]


def receive(conn):
    data = bytearray()
    while b"\n" not in data:
        chunk = conn.recv(4096)
        require(bool(chunk),"Missing witness response")
        data.extend(chunk)
        require(len(data) <= MAX_MESSAGE,"Oversized witness message")
    line, tail = bytes(data).split(b"\n",1)
    require(not tail,"Unexpected additional message")
    return json.loads(line)


def send(conn, value):
    conn.sendall(canonical(value).encode()+b"\n")


def serve(store, path, operator_uid, *, ready=None, stop=None):
    """One local request per connection. Socket ACL plus Linux peer UID."""
    path = Path(path)
    require(not path.exists() and not path.is_symlink(),"Socket already exists")
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as server:
        server.bind(str(path))
        try:
            # Directory traversal and socket group access must be configured by custodian.
            os.chmod(path,0o660)
            server.listen(16)
            server.settimeout(.2)
            if ready is not None:
                ready.set()
            while stop is None or not stop.is_set():
                try:
                    conn,_ = server.accept()
                except TimeoutError:
                    continue
                with conn:
                    conn.settimeout(3)
                    try:
                        require(peer_uid(conn) == operator_uid,"Operator UID denied")
                        result = store.request(receive(conn))
                        response = {"store_id":store.store_id,"ok":True,"state":result}
                    except Exception as exc:
                        response = {"store_id":store.store_id,"ok":False,"error":type(exc).__name__+": "+str(exc)}
                    try:
                        send(conn,response)
                    except OSError:
                        pass  # Possible lost acknowledgement; never undo durable state.
        finally:
            path.unlink(missing_ok=True)


class WitnessClient:
    def __init__(self, path, store_id, custodian_uid, timeout=3):
        require(type(custodian_uid) is int and custodian_uid >= 0,"Invalid custodian UID")
        require(isinstance(store_id,str) and re.fullmatch(r"[0-9a-f]{32}",store_id) is not None,"Invalid pinned store ID")
        self.path, self.store_id, self.uid, self.timeout = str(path),store_id,custodian_uid,timeout

    def call(self, stream, op, **args):
        with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as conn:
            conn.settimeout(self.timeout)
            conn.connect(self.path)
            require(peer_uid(conn) == self.uid,"Custodian UID mismatch")
            send(conn,{"store_id":self.store_id,"stream":stream,"op":op,**args})
            reply = receive(conn)
        require(reply.get("store_id") == self.store_id,"Custodian identity mismatch")
        require(reply.get("ok") is True,"Custodian rejected: "+str(reply.get("error")))
        result = reply["state"]
        return None if result is None else state(**result)

    def head(self, stream):
        return self.call(stream,"head")

    def enroll(self, stream, nxt):
        require(self.call(stream,"enroll",next=nxt) == nxt,"Invalid enrollment acknowledgement")

    def advance(self, stream, prior, nxt):
        require(self.call(stream,"advance",prior=prior,next=nxt) == nxt,"Invalid advance acknowledgement")


class StdioWitnessClient(WitnessClient):
    """Fixed trusted broker executable; no socket required.

    The OS/custodian must configure the executable and account boundary.
    A broker's reported UID is NOT a peer-credential authentication.
    """
    def __init__(self, command, store_id, custodian_uid, timeout=5):
        super().__init__("",store_id,custodian_uid,timeout)
        require(isinstance(command,(tuple,list)) and bool(command),"Broker command required")
        self.command = tuple(command)

    def call(self, stream, op, **args):
        payload = canonical({"store_id":self.store_id,"stream":stream,"op":op,**args})
        require(len(payload.encode()) <= MAX_MESSAGE,"Oversized witness request")
        result = subprocess.run(self.command,input=payload+"\n",text=True,capture_output=True,
                                timeout=self.timeout,check=True)
        require(len(result.stdout.encode()) <= MAX_MESSAGE,"Oversized witness response")
        reply = json.loads(result.stdout)
        require(reply.get("store_id")==self.store_id and reply.get("custodian_uid")==self.uid,
                "Broker identity mismatch")
        require(reply.get("ok") is True,"Custodian rejected: "+str(reply.get("error")))
        value = reply["state"]
        return None if value is None else state(**value)


class AnchoredJournal:
    """Require every committed event to be witnessed before acknowledgement."""
    def __init__(self, db, receipt, manifest, client, stream, *, create=False):
        self.client,self.stream = client,stream
        self.db,self.receipt = Path(db).resolve(),Path(receipt).resolve()
        self.pending = Path(str(self.db)+".custody-pending")
        self.local = None
        self.guard = None
        self.poisoned = False
        guard_path = Path(str(self.db)+".custody-lock")
        reserved = {self.db,self.pending,guard_path,*(Path(str(self.db)+suffix) for suffix in
                    (".lock","-journal","-wal","-shm"))}
        require(self.receipt not in reserved,"Receipt/journal sidecar alias")
        try:
            require(not guard_path.is_symlink() and (not guard_path.exists() or guard_path.stat().st_nlink==1),"Unsafe custody lock")
            self.guard = guard_path.open("a")
            fcntl.flock(self.guard,fcntl.LOCK_EX | fcntl.LOCK_NB)
            require(not self.pending.exists() and not self.pending.is_symlink(),"Pending custody transaction; preserve evidence")
            require(self.db.exists() == self.receipt.exists(),"Missing local artifact")
            config = digest(manifest)
            genesis = state(config,0,config)
            if create:
                require(not self.db.exists(),"Refuse existing history enrollment")
                # Anchor first. Failed local initialization cannot be retried under same ID.
                require(client.head(stream) is None,"Witness already enrolled; do not recreate")
                write_receipt(self.pending,{"stream":stream,"prior":None,"next":genesis})
                client.enroll(stream,genesis)
                self.local = Journal(self.db,self.receipt,manifest)
                self.check()
                self._clear_pending()
            else:
                require(self.db.exists(),"Missing local history; do not recreate")
                require(client.head(stream) is not None,"Missing independent anchor")
                self.local = Journal(self.db,self.receipt,manifest)
                self.check()
        except BaseException:
            self.poisoned = True
            self.close()
            raise

    @property
    def count(self):
        return self.local.count

    @property
    def head(self):
        return self.local.head

    @property
    def events(self):
        return self.local.events

    def check(self):
        require(not self.poisoned,"Custody halted; reconciliation required")
        try:
            local = state(self.local.config,self.count,self.head)
            require(self.client.head(self.stream) == local,"Independent witness/local mismatch")
            return local
        except BaseException:
            self.poisoned = True
            raise

    def _clear_pending(self):
        self.pending.unlink()
        fsync_dir(self.pending.parent)

    def append(self,event):
        try:
            prior = self.check()
            nxt = state(prior["config"],prior["count"]+1,digest([prior["head"],prior["count"]+1,event]))
            require(not self.pending.exists(),"Unresolved pending transaction")
            write_receipt(self.pending,{"stream":self.stream,"prior":prior,"next":nxt})
            self.local.append(event)
            require(state(self.local.config,self.count,self.head) == nxt,"Local commit mismatch")
            self.client.advance(self.stream,prior,nxt)
            self.check()
            self._clear_pending()
        except BaseException:
            self.poisoned = True
            raise

    def close(self):
        if self.local is not None:
            self.local.close()
            self.local = None
        if self.guard is not None:
            self.guard.close()
            self.guard = None

    def __enter__(self):
        return self

    def __exit__(self,*exc):
        self.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command",required=True)
    for command in ("init","serve","audit","request"):
        p = sub.add_parser(command)
        p.add_argument("--store",type=Path,required=True)
        if command == "serve":
            p.add_argument("--socket",type=Path,required=True)
            p.add_argument("--operator-uid",type=int,required=True)
        if command == "audit":
            p.add_argument("--stream",required=True)
    args = parser.parse_args()
    store = WitnessStore(args.store,create=args.command=="init")
    if args.command == "init":
        print(canonical({"store_id":store.store_id,"custodian_uid":os.getuid()}))
    elif args.command == "serve":
        serve(store,args.socket,args.operator_uid)
    elif args.command == "request":
        try:
            raw = sys.stdin.buffer.readline(MAX_MESSAGE+1)
            require(len(raw)<=MAX_MESSAGE and raw.endswith(b"\n") and not sys.stdin.buffer.read(1),
                    "Malformed broker request")
            result = store.request(json.loads(raw))
            reply={"store_id":store.store_id,"custodian_uid":os.getuid(),"ok":True,"state":result}
        except Exception as exc:
            reply={"store_id":store.store_id,"custodian_uid":os.getuid(),"ok":False,
                   "error":type(exc).__name__+": "+str(exc)}
        print(canonical(reply))
    else:
        print(canonical(store.audit(args.stream)))


if __name__ == "__main__":
    main()
