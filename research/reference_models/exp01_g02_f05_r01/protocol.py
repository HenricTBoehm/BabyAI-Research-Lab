"""Fixed predeclared synthetic triples; no environment dispatcher or live input."""
import hashlib
import json
import re
from fractions import Fraction as Q
SCOPE="EXP-G02-F05-R01-SYNTHETIC-ONLY"
POLICY="EXP-G01-F03-DIRICHLET-BRIER-v0.1.0"
MODEL_SCOPE="SYNTHETIC-DEVELOPMENT-ONLY"
MAX_FRAME=2048
MAX_ATTEMPTS=8
WALL=120
RAM=128*1024*1024
OUTPUT=16*1024*1024
HEX=re.compile(r"[0-9a-f]{64}")
OBS=("plain","marked","textured")
ACTIONS=("observe","explore","switch")
# Fixed test vector declared before execution, never chosen in response to learner.
SCRIPT=(("plain","observe","plain"),("plain","explore","marked"),
        ("marked","observe","marked"),("marked","explore","plain"),
        ("plain","switch","plain"),("plain","observe","plain"),
        ("plain","explore","marked"),("marked","switch","marked"))
class Hold(RuntimeError): pass
def require(ok,msg):
    if not ok: raise Hold(msg)
def canonical(v):
    return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")
def digest(v): return hashlib.sha256(canonical(v)).hexdigest()
def encode(v):
    raw=canonical(v)
    require(0<len(raw)<=MAX_FRAME,"frame bound")
    return raw+b"\n"
def decode(raw):
    require(type(raw) is bytes and 1<len(raw)<=MAX_FRAME+1 and raw.endswith(b"\n"),"frame shape")
    try:
        v=json.loads(raw[:-1].decode("ascii"))
        require(type(v) is dict and encode(v)==raw,"noncanonical frame")
    except (ValueError,TypeError,RecursionError,UnicodeError) as exc: raise Hold("malformed frame") from exc
    return v
def session(token):
    require(type(token) is str and HEX.fullmatch(token) is not None,"session")
    return "EXP-F02-SYNTHETIC-R01-"+token[:40].upper()
def manifest(token):
    return {"schema":"EXP-G01-F02-v0.1.0","scope":MODEL_SCOPE,"session":session(token),"max_steps":64}
def request(token,binding,n,kind):
    session(token)
    require(type(binding) is str and HEX.fullmatch(binding) is not None,"manifest binding")
    require(type(n) is int and 0<=n<=MAX_ATTEMPTS,"prefix bound")
    require(kind in ("PROPOSE","VERIFY-PREFIX") and (kind!="PROPOSE" or n<MAX_ATTEMPTS),"kind")
    return {"scope":SCOPE,"token":token,"binding":binding,"seq":2*n+int(kind=="VERIFY-PREFIX"),
            "kind":kind,"prefix":[list(t) for t in SCRIPT[:n]]}
def parse(raw):
    d=decode(raw)
    require(type(d.get("prefix")) is list,"prefix type")
    require(raw==encode(request(d.get("token"),d.get("binding"),len(d["prefix"]),d.get("kind"))),"request disagreement")
    return d
def records(token,n):
    m=manifest(token); md=digest(m); head=digest(["F02-GENESIS",m]); out=[]
    for k,(before,action,after) in enumerate(SCRIPT[:n],1):
        i={"ordinal":k,"manifest":md,"prior_head":head,"action":action,"before":before,
           "identity":digest(["F02-INTENT",md,k,head,action,before])}
        data={"intent":i,"after":after}; head=digest(["F02-COMMIT",data])
        out.append((data,head))
    return out
def frac(q): return [q.numerator,q.denominator]
def reference(token,n):
    """Independent exact rational specification, no environment call."""
    m=manifest(token); md=digest(m); head=digest(["F02-GENESIS",m])
    cells=[([1,1,1],[]) for _ in range(9)]
    def scores(before):
        off=OBS.index(before)*3; result=[]
        for counts,losses in cells[off:off+3]:
            prog=(sum(losses[:2])-sum(losses[2:]))/2 if len(losses)==4 else Q(0)
            result.append(max(Q(0),prog)+Q(1,sum(counts)-2))
        return result
    for data,head in records(token,n):
        i=data["intent"]; before=i["before"]; action=i["action"]; after=data["after"]
        v=scores(before); selected=max(range(3),key=lambda k:v[k])
        require(ACTIONS[selected]==action,"fixed script not policy-consistent")
        counts,losses=cells[OBS.index(before)*3+selected]
        prob=[Q(x,sum(counts)) for x in counts]
        loss=sum((x-int(k==OBS.index(after)))**2 for k,x in enumerate(prob))
        counts[OBS.index(after)]+=1; losses.append(loss); del losses[:-4]
    state={"policy":POLICY,"scope":MODEL_SCOPE,"manifest":md,"head":head,"steps":n,
           "cells":[{"counts":a,"losses":[frac(v) for v in b]} for a,b in cells]}
    action=None
    if n<MAX_ATTEMPTS:
        v=scores(SCRIPT[n][0]); action=ACTIONS[max(range(3),key=lambda k:v[k])]
    return state,action
def response(req,model_hash,action):
    n=len(req["prefix"]); state,expected=reference(req["token"],n)
    require(model_hash==digest(state) and action==(expected if req["kind"]=="PROPOSE" else None),"model/proposal mismatch")
    return {"scope":SCOPE,"token":req["token"],"binding":req["binding"],"seq":req["seq"],
            "request_sha256":digest(req),"head":state["head"],"steps":n,"model_sha256":model_hash,"action":action}
def expected(req):
    state,action=reference(req["token"],len(req["prefix"]))
    return response(req,digest(state),action if req["kind"]=="PROPOSE" else None)
def verify_response(raw,req):
    decode(raw); require(raw==encode(expected(req)),"response disagreement")
