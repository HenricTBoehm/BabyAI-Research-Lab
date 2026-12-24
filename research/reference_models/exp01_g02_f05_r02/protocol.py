"""Prefix-only wire contract. No fixture, script, or controller imports."""
import hashlib
import json
import re

SCOPE = "EXP-G02-F05-R02-SYNTHETIC-ONLY"
MODEL_SCOPE = "SYNTHETIC-DEVELOPMENT-ONLY"
POLICY = "EXP-G01-F03-DIRICHLET-BRIER-v0.1.0"
OBS = ("plain", "marked", "textured")
ACTIONS = ("observe", "explore", "switch")
MAX_ATTEMPTS = 8
MAX_FRAME = 2048
OUTPUT = 16 * 1024 * 1024
HEX = re.compile(r"[0-9a-f]{64}")


class Hold(RuntimeError):
    pass


def require(condition, reason):
    if not condition:
        raise Hold(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def encode(value):
    raw = canonical(value) + b"\n"
    require(len(raw) <= MAX_FRAME, "frame bound")
    return raw


def decode(raw):
    require(type(raw) is bytes and 1 < len(raw) <= MAX_FRAME and raw.endswith(b"\n"), "frame shape")
    try:
        value = json.loads(raw.decode("ascii"))
        require(type(value) is dict and encode(value) == raw, "noncanonical frame")
    except (ValueError, RecursionError) as exc:
        raise Hold("malformed frame") from exc
    return value


def session(token):
    require(type(token) is str and HEX.fullmatch(token), "session identity")
    return "EXP-F02-SYNTHETIC-R02-" + token[:40].upper()


def manifest(token):
    return {"schema": "EXP-G01-F02-v0.1.0", "scope": MODEL_SCOPE,
            "session": session(token), "max_steps": 64}


def request(token, binding, prefix, kind, observation=None):
    session(token)
    require(type(binding) is str and HEX.fullmatch(binding), "manifest binding")
    require(type(prefix) in (tuple, list) and len(prefix) <= MAX_ATTEMPTS, "prefix bound")
    for triple in prefix:
        require(type(triple) in (tuple, list) and len(triple) == 3, "triple shape")
        before, action, after = triple
        require(before in OBS and action in ACTIONS and after in OBS, "invalid triple")
    require(kind in ("PROPOSE", "VERIFY-PREFIX", "FINAL-REPLAY"), "request kind")
    n = len(prefix)
    require((kind == "PROPOSE" and n < MAX_ATTEMPTS and observation in OBS
             and (not n or observation == prefix[-1][2]))
            or (observation is None and (kind == "VERIFY-PREFIX" and n > 0
                                        or kind == "FINAL-REPLAY" and n == MAX_ATTEMPTS)),
            "request phase or observation")
    result = {"scope": SCOPE, "token": token, "binding": binding,
              "seq": 2*n + (kind != "VERIFY-PREFIX"), "kind": kind,
              "prefix": [list(triple) for triple in prefix]}
    if kind == "PROPOSE":
        result["observation"] = observation
    return result


def parse(raw):
    value = decode(raw)
    require(raw == encode(request(value.get("token"), value.get("binding"),
                                  value.get("prefix"), value.get("kind"),
                                  value.get("observation"))), "request disagreement")
    return value


def records(token, prefix):
    m = manifest(token)
    md, head = digest(m), digest(["F02-GENESIS", m])
    for ordinal, (before, action, after) in enumerate(prefix, 1):
        intent = {"ordinal": ordinal, "manifest": md, "prior_head": head,
                  "action": action, "before": before,
                  "identity": digest(["F02-INTENT", md, ordinal, head, action, before])}
        payload = {"intent": intent, "after": after}
        head = digest(["F02-COMMIT", payload])
        yield payload, head


def response(req, head, model_hash, action):
    require((req["kind"] == "PROPOSE" and action in ACTIONS)
            or (req["kind"] != "PROPOSE" and action is None), "response action")
    return {"scope": SCOPE, "token": req["token"], "binding": req["binding"],
            "seq": req["seq"], "request_sha256": digest(req), "head": head,
            "steps": len(req["prefix"]), "model_sha256": model_hash, "action": action}
