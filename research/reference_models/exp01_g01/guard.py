"""EXP-G01, non-executing candidate control contract.

No learner, world transition, files, RNG, network, process or execution
callbacks. Only explicit synthetic evidence/guards for development tests.
"""
from dataclasses import dataclass, replace
from enum import StrEnum
import hashlib
import json
import re
from fixture import Action, FIXTURE_ID, ObservationFrame

SCOPE = "SYNTHETIC-DEVELOPMENT-ONLY"
SEED_DOMAIN_CANDIDATE = "EXP-01-v1-CANDIDATE-UNRESERVED"
RUN_ID = "EXP-G01-SYMBOLIC-TEST"
HEX = re.compile(r"[0-9a-f]{64}")
ACTIONS = tuple(a.value for a in Action)
MAX_STEPS = 64
MAX_TIME_NS = 120_000_000_000
MAX_RAM_BYTES = 128 * 1024 * 1024
MAX_OUTPUT_BYTES = 16 * 1024 * 1024

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",",":"),
                                     ensure_ascii=True).encode("ascii")).hexdigest()

def positive_int(x):
    return type(x) is int and x > 0

class ExecutionDenied(RuntimeError):
    pass

def launch(*args, **kwargs):
    """The ONLY declared execution interface. Always deny, before using input."""
    raise ExecutionDenied("EXP-G03 NOT AUTHORIZED; no exploration or pilot launch")

class Phase(StrEnum):
    READY = "SYNTHETIC_READY"
    PENDING = "SYNTHETIC_PENDING"
    HOLD = "HOLD"
    COMPLETE = "SYNTHETIC_LIMIT_REACHED"

@dataclass(frozen=True, slots=True)
class CandidateLimits:
    steps: int = MAX_STEPS
    time_ns: int = MAX_TIME_NS
    ram_bytes: int = MAX_RAM_BYTES
    output_bytes: int = MAX_OUTPUT_BYTES

    def __post_init__(self):
        for value, ceiling in zip((self.steps,self.time_ns,self.ram_bytes,self.output_bytes),
                                  (MAX_STEPS,MAX_TIME_NS,MAX_RAM_BYTES,MAX_OUTPUT_BYTES)):
            if not positive_int(value) or value > ceiling:
                raise ValueError("invalid symbolic development limit")

@dataclass(frozen=True, slots=True)
class Sample:
    elapsed_ns: int
    ram_bytes: int
    output_bytes: int
    # Symbolic assertions ONLY; not OS proofs, actual attestations or live metrics.
    isolation_claim: bool = True
    identity_claim: bool = True
    writable_scope_claim: bool = True

    def valid(self):
        return (all(type(v) is int and v >= 0 for v in
                    (self.elapsed_ns,self.ram_bytes,self.output_bytes))
                and self.isolation_claim is True and self.identity_claim is True
                and self.writable_scope_claim is True)

@dataclass(frozen=True, slots=True)
class Intent:
    ordinal: int
    action: str
    before: str
    prior_head: str
    manifest: str
    identity: str

@dataclass(frozen=True, slots=True)
class SymbolicReceipt:
    """A synthetic statement, never actual evidence of persistence."""
    ordinal: int
    manifest: str
    intent_id: str
    prior_head: str
    after: str
    db_head: str
    receipt_head: str
    db_confirmed: bool
    receipt_confirmed: bool

@dataclass(frozen=True, slots=True)
class GuardState:
    limits: CandidateLimits = CandidateLimits()
    scope: str = SCOPE
    phase: Phase = Phase.READY
    model_steps: int = 0
    head: str = ""
    last_sample: Sample = Sample(0,0,0)
    pending: Intent | None = None
    stop_reason: str = ""
    evidence: tuple[SymbolicReceipt, ...] = ()

    @property
    def manifest(self):
        return digest({"scope":SCOPE,"id":RUN_ID,"fixture":FIXTURE_ID,
                       "namespace":SEED_DOMAIN_CANDIDATE,
                       "limits":[self.limits.steps,self.limits.time_ns,
                                 self.limits.ram_bytes,self.limits.output_bytes]})

def initial(limits=CandidateLimits()):
    """Synthetic test state, NOT G03 release, no actual run or seed."""
    if type(limits) is not CandidateLimits:
        raise ValueError("invalid symbolic limits")
    s = GuardState(limits=limits)
    return replace(s,head=digest(["synthetic-genesis",s.manifest]))

def halt(s, reason):
    if s.phase is Phase.HOLD:
        return s
    return replace(s,phase=Phase.HOLD,stop_reason=reason)

def sample_reason(s, sample):
    if type(sample) is not Sample or not sample.valid():
        return "missing-or-invalid-symbolic-boundary"
    if sample.elapsed_ns < s.last_sample.elapsed_ns:
        return "nonmonotone-time"
    if (sample.elapsed_ns >= s.limits.time_ns or sample.ram_bytes >= s.limits.ram_bytes
            or sample.output_bytes >= s.limits.output_bytes):
        return "resource-limit"
    return ""

def prepare(s, action, frame, sample):
    """Pure symbolic intent; never dispatch to fixture or learner."""
    if s.phase is not Phase.READY:
        return halt(s,"not-ready") if s.phase is not Phase.HOLD else s
    if s.scope != SCOPE or s.pending is not None or s.model_steps >= s.limits.steps:
        return halt(s,"invalid-scope-or-cap")
    reason = sample_reason(s,sample)
    if reason:
        return halt(s,reason)
    if type(action) is not str or action not in ACTIONS:
        return halt(s,"invalid-action")
    if type(frame) is not ObservationFrame:
        return halt(s,"invalid-observation-frame")
    identity = digest([s.manifest,s.model_steps+1,s.head,action,frame.observation])
    intent = Intent(s.model_steps+1,action,frame.observation,s.head,s.manifest,identity)
    return replace(s,phase=Phase.PENDING,pending=intent,last_sample=sample)

def expected_head(intent, after):
    return digest([intent.manifest,intent.ordinal,intent.prior_head,intent.identity,after])

def confirm(s, receipt, sample):
    """Pure synthetic receipt check; unknown outcomes remain pending on HOLD."""
    if s.phase is Phase.HOLD:
        return s
    if s.phase is not Phase.PENDING or s.pending is None:
        return halt(s,"no-pending-intent")
    p = s.pending
    reason = sample_reason(s,sample)
    if reason:
        return halt(s,reason)
    if type(receipt) is not SymbolicReceipt:
        return halt(s,"missing-receipt")
    # Validate binding and strict types before constructing expected head.
    if (type(receipt.ordinal) is not int or receipt.ordinal != p.ordinal
            or receipt.manifest != p.manifest or receipt.intent_id != p.identity
            or receipt.prior_head != p.prior_head
            or receipt.db_confirmed is not True or receipt.receipt_confirmed is not True):
        return halt(s,"uncertain-or-mismatched-commit")
    try:
        ObservationFrame(receipt.after,ACTIONS)
    except (ValueError,TypeError):
        return halt(s,"invalid-observation")
    head = expected_head(p,receipt.after)
    if (type(receipt.db_head) is not str or type(receipt.receipt_head) is not str
            or not HEX.fullmatch(receipt.db_head) or not HEX.fullmatch(receipt.receipt_head)
            or receipt.db_head != head or receipt.receipt_head != head):
        return halt(s,"head-mismatch")
    n = s.model_steps+1
    return replace(s,model_steps=n,head=head,pending=None,last_sample=sample,
                   evidence=s.evidence+(receipt,),
                   phase=Phase.COMPLETE if n == s.limits.steps else Phase.READY)

def interrupt(s):
    """No deletion, retry or resume. A pending intent is preserved on HOLD."""
    return halt(s,"interrupted-or-uncertain")

if __name__ == "__main__":
    # No actual argument or authorization parsing; even an asserted approval fails.
    import sys
    try:
        launch()
    except ExecutionDenied as exc:
        print(str(exc),file=sys.stderr)
        raise SystemExit(2)
