"""Pure F03 synthetic model and bounded byte protocol; no execution API.

The trusted controller, not this model, verifies local persistence. A
well-formed frame is not an authorization or independent durability proof.
"""
from dataclasses import dataclass, replace
from fractions import Fraction
import hashlib
import json
import re
import sys

SCOPE = "SYNTHETIC-DEVELOPMENT-ONLY"
POLICY = "EXP-G01-F03-DIRICHLET-BRIER-v0.1.0"
ACTIONS = ("observe", "explore", "switch")
OBS = ("plain", "marked", "textured")
MAX_STEPS = 64
MAX_FRAME = 2048
HEX = re.compile(r"[0-9a-f]{64}")
class Hold(RuntimeError):
    pass

def require(ok, reason):
    if not ok:
        raise Hold(reason)

def launch(*args, **kwargs):
    raise Hold("EXP-G03 NOT AUTHORIZED; no exploration or pilot launch")

def canonical(data):
    return json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)

def digest(data):
    return hashlib.sha256(canonical(data).encode("ascii")).hexdigest()

def is_hex(value):
    return type(value) is str and HEX.fullmatch(value) is not None

def encode(data):
    frame = canonical(data).encode("ascii")
    require(len(frame) <= MAX_FRAME,"frame exceeds bound")
    return frame

def decode(frame):
    require(type(frame) is bytes and 0 < len(frame) <= MAX_FRAME,"invalid frame type or size")
    try:
        data = json.loads(frame.decode("ascii"))
        require(encode(data) == frame and type(data) is dict,"noncanonical or nonobject frame")
    except (UnicodeError,ValueError,TypeError,RecursionError) as exc:
        raise Hold("invalid frame encoding") from exc
    return data

def q(value):
    return [value.numerator,value.denominator]

@dataclass(frozen=True,slots=True)
class Cell:
    counts: tuple[int,int,int] = (1,1,1)
    losses: tuple[Fraction,...] = ()
    @property
    def visits(self):
        return sum(self.counts)-3

@dataclass(frozen=True,slots=True)
class State:
    manifest: str
    head: str
    steps: int
    cells: tuple[Cell,...]

    def fingerprint(self):
        return digest({"policy":POLICY,"scope":SCOPE,"manifest":self.manifest,
                       "head":self.head,"steps":self.steps,
                       "cells":[{"counts":list(c.counts),"losses":[q(v) for v in c.losses]} for c in self.cells]})

def initial(manifest,genesis):
    require(is_hex(manifest) and is_hex(genesis),"bad manifest or genesis binding")
    return State(manifest,genesis,0,tuple(Cell() for _ in range(9)))

def validate_state(s):
    require(type(s) is State and is_hex(s.manifest) and is_hex(s.head)
            and type(s.steps) is int and 0 <= s.steps <= MAX_STEPS
            and type(s.cells) is tuple and len(s.cells) == 9,"bad model state")
    for c in s.cells:
        require(type(c) is Cell and type(c.counts) is tuple and len(c.counts)==3
                and all(type(n) is int and 1 <= n <= MAX_STEPS+1 for n in c.counts)
                and type(c.losses) is tuple and len(c.losses)==min(c.visits,4)
                and all(type(v) is Fraction and 0 <= v <= 2 for v in c.losses),
                "bad cell state")
    require(sum(c.visits for c in s.cells)==s.steps,"inconsistent visits")

def cell_index(before,action):
    require(type(before) is str and before in OBS and type(action) is str and action in ACTIONS,
            "invalid observation or action")
    return OBS.index(before)*3+ACTIONS.index(action)

def probabilities(c):
    return tuple(Fraction(n,sum(c.counts)) for n in c.counts)

def brier(p,after):
    require(type(after) is str and after in OBS,"invalid outcome")
    return sum((v-int(i==OBS.index(after)))**2 for i,v in enumerate(p))

def progress(c):
    # Prequential loss for THIS observation/action context only.
    if len(c.losses)<4:
        return Fraction(0)
    return (sum(c.losses[:2])-sum(c.losses[2:]))/2

def score(c):
    return max(Fraction(0),progress(c)) + Fraction(1,c.visits+1)

def shared(s):
    return {"scope":SCOPE,"policy":POLICY,"manifest":s.manifest,"prior_head":s.head,
            "model_hash":s.fingerprint()}

def proposal_frame(s,before):
    return encode({**shared(s),"kind":"PROPOSE","before":before})

def committed_frame(s,ordinal,action,before,after,intent_id,record_head):
    return encode({**shared(s),"kind":"COMMITTED-SYNTHETIC","ordinal":ordinal,
                   "action":action,"before":before,"after":after,"intent_id":intent_id,
                   "record_head":record_head})

def propose(s,before):
    require(type(before) is str and before in OBS,"invalid observation")
    require(s.steps<MAX_STEPS,"model step limit")
    cells = tuple(s.cells[cell_index(before,a)] for a in ACTIONS)
    scores = tuple(score(c) for c in cells)
    n = max(range(3),key=lambda n:scores[n]) # fixed canonical tie order
    return {"scope":SCOPE,"policy":POLICY,"kind":"PROPOSAL","model_hash":s.fingerprint(),
            "before":before,"action":ACTIONS[n],"scores":[q(x) for x in scores],
            "progress":[q(progress(c)) for c in cells],
            "visits":[c.visits for c in cells],
            "prediction":[q(x) for x in probabilities(cells[n])]}

def handle(s,frame):
    """Pure bounded request/response. Returns new immutable state and response bytes.

    A syntactically valid commit frame can be forged by a local caller. The
    controller adapter MUST verify the actual F02 journal before invoking this
    function; this module has no journal or filesystem access.
    """
    validate_state(s)
    data = decode(frame)
    common = shared(s)
    require(all(data.get(k)==v for k,v in common.items()),"stale or foreign frame binding")
    kind = data.get("kind")
    if kind=="PROPOSE":
        require(set(data)==set(common)|{"kind","before"},"unexpected proposal fields")
        return s,encode(propose(s,data["before"]))
    require(kind=="COMMITTED-SYNTHETIC","unsupported request")
    require(set(data)==set(common)|{"kind","ordinal","action","before","after","intent_id","record_head"},
            "unexpected commit fields")
    n,action,before,after = data["ordinal"],data["action"],data["before"],data["after"]
    require(type(n) is int and n==s.steps+1 and n<=MAX_STEPS,"out-of-order ordinal")
    chosen = propose(s,before)
    require(action==chosen["action"],"commit not bound to deterministic policy choice")
    idx = cell_index(before,action)
    require(type(after) is str and after in OBS,"invalid outcome")
    i = digest(["F02-INTENT",s.manifest,n,s.head,action,before])
    payload = {"intent":{"ordinal":n,"prior_head":s.head,"manifest":s.manifest,
                         "action":action,"before":before,"identity":i},"after":after}
    h = digest(["F02-COMMIT",payload])
    require(data["intent_id"]==i and data["record_head"]==h,"intent or journal head mismatch")
    old = s.cells[idx]
    pre = probabilities(old)
    loss = brier(pre,after) # BEFORE update; no fit-to-same-outcome improvement
    counts = tuple(v+int(k==OBS.index(after)) for k,v in enumerate(old.counts))
    new = Cell(counts,(old.losses+(loss,))[-4:])
    cells = list(s.cells)
    cells[idx] = new
    result = replace(s,head=h,steps=n,cells=tuple(cells))
    validate_state(result)
    return result,encode({"scope":SCOPE,"policy":POLICY,"kind":"MODEL-UPDATED-SYNTHETIC",
                          "ordinal":n,"head":h,"model_hash":result.fingerprint(),
                          "before":before,"action":action,"after":after,
                          "prediction_before":[q(x) for x in pre],"brier_before":q(loss),
                          "prediction_after":[q(x) for x in probabilities(new)],
                          "progress_after":q(progress(new))})

if __name__=="__main__":
    try:
        launch()
    except Hold as exc:
        print(str(exc),file=sys.stderr)
        raise SystemExit(2)
