"""Private, one-record synthetic checkpoint; no writer reopen or resume API."""
import hashlib
import os
from pathlib import Path

class Hold(RuntimeError): pass
def require(ok,msg):
    if not ok: raise Hold(msg)
NAME="model-checkpoint.json"
PENDING="model-checkpoint.pending"
LIMIT=8192

def model(p,req):
    i=req["payload"]["intent"]
    cells=[{"counts":[1,1,1],"losses":[]} for _ in range(9)]
    cells[0]={"counts":[1,2,1],"losses":[[2,3]]}
    state={"policy":p.POLICY,"scope":p.MODEL_SCOPE,"manifest":i["manifest"],
           "head":req["head"],"steps":1,"cells":cells}
    require(p.digest(state)==p.model_hash(req,True),"model formula disagreement")
    return state

def expected(p,gate):
    require(type(gate.snapshot) is dict and set(gate.snapshot)=={"journal.sqlite3","receipts/0001.json"},"missing journal snapshot")
    req=gate.req
    raw=p.encode(p.response(req,p.expected_update(req)))
    return {"schema":"EXP-G02-F04-B-v0.1.0","scope":"SYNTHETIC-DEVELOPMENT-ONLY",
            "journal_session":gate.session,"journal_head":req["head"],
            "request":req,"journal_files":gate.snapshot,
            "response_sha256":hashlib.sha256(raw).hexdigest(),
            "model":model(p,req),"model_sha256":p.model_hash(req,True)}

def _checkpoint(label):
    """Fixed test fault injection point."""

def publish(j,p,gate,root):
    root=Path(root)
    require(gate.state=="COMPLETE" and gate.accepted is not None,"no completed exchange")
    require(root==gate.root.parent,"foreign checkpoint root")
    j.private_dir(root)
    require(set(x.name for x in root.iterdir())=={"journal"},"existing checkpoint or unexpected artifact")
    gate._audit()
    value=expected(p,gate)
    require(gate.accepted==value["response_sha256"],"accepted response mismatch")
    raw=p.canonical(value)+b"\n"
    require(len(raw)<=LIMIT,"checkpoint bound")
    fd=os.open(root/PENDING,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        _checkpoint("created")
        view=memoryview(raw)
        while view:
            n=os.write(fd,view); require(n>0,"checkpoint write failed"); view=view[n:]
        _checkpoint("written")
        os.fsync(fd)
        _checkpoint("file-synced")
    finally: os.close(fd)
    # No overwrite. A crash with both names present is explicitly ambiguous.
    os.link(root/PENDING,root/NAME,follow_symlinks=False)
    _checkpoint("linked")
    os.unlink(root/PENDING)
    _checkpoint("unlinked")
    j.fsync_dir(root)
    _checkpoint("dir-synced")
    anchor=hashlib.sha256(raw).hexdigest()
    reopen(j,p,gate,root,anchor)
    return anchor

def reopen(j,p,gate,root,anchor):
    """Read-only check against caller-held anchor and actual verified journal.
    Returns canonical state only, never permission to execute or resume."""
    root=Path(root)
    require(root==gate.root.parent and p.HEX.fullmatch(anchor or "") is not None,"missing/foreign anchor")
    j.private_dir(root)
    require(set(x.name for x in root.iterdir())=={"journal",NAME},"incomplete checkpoint layout")
    file=root/NAME; j.private_file(file)
    require(file.stat().st_size<=LIMIT,"checkpoint bound")
    raw=file.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==anchor,"checkpoint anchor mismatch")
    gate._audit()
    value=expected(p,gate)
    require(raw==p.canonical(value)+b"\n","checkpoint/replay specification mismatch")
    return value
