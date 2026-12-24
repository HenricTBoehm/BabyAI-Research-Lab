"""One fixed synthetic commit exchange. No environment or persistence API."""
import hashlib
import json
import re

SCOPE="EXP-G02-F03-SYNTHETIC-DEVELOPMENT-ONLY"
MODEL_SCOPE="SYNTHETIC-DEVELOPMENT-ONLY"
POLICY="EXP-G01-F03-DIRICHLET-BRIER-v0.1.0"
MAX_FRAME=2048
HEX=re.compile(r"[0-9a-f]{64}")
class Hold(RuntimeError): pass

def require(ok,msg):
    if not ok: raise Hold(msg)

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def encode(value):
    raw=canonical(value)
    require(0<len(raw)<=MAX_FRAME,"frame bound")
    return raw+b"\n"

def decode(raw):
    require(type(raw) is bytes and 1<len(raw)<=MAX_FRAME+1 and raw.endswith(b"\n"),"frame shape")
    try:
        data=json.loads(raw[:-1].decode("ascii"))
        require(type(data) is dict and encode(data)==raw,"noncanonical frame")
    except (ValueError,TypeError,RecursionError,UnicodeError) as exc:
        raise Hold("malformed frame") from exc
    return data

def journal_session(token):
    require(type(token) is str and HEX.fullmatch(token) is not None,"invalid session")
    return "EXP-F02-SYNTHETIC-G02-F03-"+token[:40].upper()

def manifest(token):
    return {"schema":"EXP-G01-F02-v0.1.0","scope":MODEL_SCOPE,
            "session":journal_session(token),"max_steps":64}

def request(token):
    m=manifest(token)
    prior=digest(["F02-GENESIS",m])
    md=digest(m)
    i={"ordinal":1,"prior_head":prior,"manifest":md,"action":"observe","before":"plain",
       "identity":digest(["F02-INTENT",md,1,prior,"observe","plain"])}
    payload={"intent":i,"after":"marked"}
    return {"scope":SCOPE,"session":token,"seq":1,"kind":"FIXED-COMMIT",
            "payload":payload,"head":digest(["F02-COMMIT",payload])}

def parse_request(raw):
    data=decode(raw)
    require(raw==encode(request(data.get("session"))),"unknown or invalid commit request")
    return data

def model_hash(req,updated):
    i=req["payload"]["intent"]
    cells=[{"counts":[1,1,1],"losses":[]} for _ in range(9)]
    if updated:
        cells[0]={"counts":[1,2,1],"losses":[[2,3]]}
    return digest({"policy":POLICY,"scope":MODEL_SCOPE,"manifest":i["manifest"],
                   "head":req["head"] if updated else i["prior_head"],
                   "steps":1 if updated else 0,"cells":cells})

def expected_update(req):
    return {"scope":MODEL_SCOPE,"policy":POLICY,"kind":"MODEL-UPDATED-SYNTHETIC",
            "ordinal":1,"head":req["head"],"model_hash":model_hash(req,True),
            "before":"plain","action":"observe","after":"marked",
            "prediction_before":[[1,3]]*3,"brier_before":[2,3],
            "prediction_after":[[1,4],[1,2],[1,4]],"progress_after":[0,1]}

def response(req,update):
    require(canonical(update)==canonical(expected_update(req)),"unexpected update")
    return {"scope":SCOPE,"session":req["session"],"seq":1,"kind":"FIXED-COMMIT-RESULT",
            "request_sha256":digest(req),"update":update,"steps":1}

def verify_response(raw,req):
    decode(raw)
    require(raw==encode(response(req,expected_update(req))),"response disagreement")
