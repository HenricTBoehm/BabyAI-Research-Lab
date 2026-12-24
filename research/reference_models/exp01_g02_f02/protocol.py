"""One fixed synthetic proposal exchange. No commit, action or launch protocol."""
import hashlib
import json
import re

SCOPE = "EXP-G02-F02-SYNTHETIC-DEVELOPMENT-ONLY"
MAX_FRAME = 2048
HEX = re.compile(r"[0-9a-f]{64}")
class Hold(RuntimeError):
    pass

def require(ok, message):
    if not ok:
        raise Hold(message)

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def encode(value):
    raw = canonical(value)
    require(0 < len(raw) <= MAX_FRAME, "frame size")
    return raw + b"\n"

def decode(raw):
    require(type(raw) is bytes and 1 < len(raw) <= MAX_FRAME+1 and raw.endswith(b"\n"),
            "frame bound or delimiter")
    try:
        value = json.loads(raw[:-1].decode("ascii"))
        require(type(value) is dict and encode(value) == raw, "noncanonical frame")
    except (ValueError, TypeError, RecursionError, UnicodeError) as exc:
        raise Hold("malformed frame") from exc
    return value

def valid_session(s):
    return type(s) is str and HEX.fullmatch(s) is not None

def request(session):
    require(valid_session(session), "invalid session")
    return {"scope": SCOPE, "session": session, "seq": 1, "kind": "FIXED-PROBE"}

def parse_request(raw):
    data = decode(raw)
    require(valid_session(data.get("session")), "invalid session")
    require(raw == encode(request(data["session"])), "unknown or invalid request")
    return data

# Independently specified initial state and exact expected pure proposal.
MANIFEST = digest(["G02-F02-FIXED-SYNTHETIC-PROPOSAL"])
GENESIS = digest(["G02-F02-SYNTHETIC-GENESIS", MANIFEST])
POLICY = "EXP-G01-F03-DIRICHLET-BRIER-v0.1.0"
MODEL = digest({"policy": POLICY, "scope": "SYNTHETIC-DEVELOPMENT-ONLY",
                "manifest": MANIFEST, "head": GENESIS, "steps": 0,
                "cells": [{"counts": [1,1,1], "losses": []} for _ in range(9)]})

def expected_proposal():
    return {"scope": "SYNTHETIC-DEVELOPMENT-ONLY", "policy": POLICY,
            "kind": "PROPOSAL", "model_hash": MODEL, "before": "plain",
            "action": "observe", "scores": [[1,1]]*3, "progress": [[0,1]]*3,
            "visits": [0]*3, "prediction": [[1,3]]*3}

def response(req, proposal):
    require(canonical(proposal) == canonical(expected_proposal()), "unexpected proposal")
    return {"scope": SCOPE, "session": req["session"], "seq": 1, "kind": "FIXED-RESULT",
            "request_sha256": digest(req), "proposal": proposal, "steps": 0}

def verify_response(raw, req):
    decode(raw)
    require(raw == encode(response(req, expected_proposal())), "response disagreement")
