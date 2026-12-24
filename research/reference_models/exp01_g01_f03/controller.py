"""Trusted synthetic F03 adapter, NOT an autonomous runner or live IPC service."""
# Direct CLI always denies, even if a dependency is missing.
if __name__=="__main__":
    import sys
    print("EXP-G03 NOT AUTHORIZED; no exploration or pilot launch",file=sys.stderr)
    raise SystemExit(2)

from pathlib import Path
import hashlib
import sys
import types
import learner as l

# Read and execute ONLY the exact known F02 source bytes, not arbitrary supplied
# modules or stale bytecode. Local trusted source pin, not a release authority.
_JOURNAL = Path(__file__).resolve().parent.parent/"exp01_g01_f02"/"journal.py"
F02_SHA256 = "4cdf2bce418a0a8d0e5b1d92dfa6ea7802c4cde377583ab7c16299da7b92a60d"
_source = _JOURNAL.read_bytes()
l.require(hashlib.sha256(_source).hexdigest()==F02_SHA256,"F02 source hash mismatch")
j = types.ModuleType("_exp01_f03_f02_journal")
j.__file__ = str(_JOURNAL)
sys.modules[j.__name__] = j
exec(compile(_source,str(_JOURNAL),"exec"),j.__dict__)

SESSION_PREFIX = "EXP-F02-SYNTHETIC-F03-V010-"

def launch(*args,**kwargs):
    return l.launch(*args,**kwargs)

def initial_model(session):
    l.require(type(session) is str and session.startswith(SESSION_PREFIX)
              and len(session)>len(SESSION_PREFIX),"wrong F03 synthetic session/policy prefix")
    m = j.manifest(session)
    return l.initial(j.digest(m),j.genesis(m))

def verified_audit(root,session,expected_head):
    l.require(l.is_hex(expected_head),"expected local anchor required")
    result = j.audit(root,session,expected_head=expected_head)
    l.require(result.status=="VERIFIED-LOCAL-SYNTHETIC" and result.head==expected_head,
              "journal not fully verified")
    return result

def expected(s,session,before,action,after):
    m = j.manifest(session)
    l.require(j.digest(m)==s.manifest,"manifest mismatch")
    i = j.make_intent(m,s.steps+1,s.head,action,before)
    _,h = j.make_record(i,after)
    return i,j.receipt_for(i,after,h)

def checked_receipt(s,root,session,intent,after,returned):
    """No model update on supplied receipt alone; verify actual local journal."""
    l.require(type(intent) is j.Intent,"wrong intent type")
    i,r = expected(s,session,intent.before,intent.action,after)
    l.require(j.canonical(intent.data())==j.canonical(i.data()),
              "wrong intent binding")
    l.require(type(returned) is j.Receipt and type(returned.ordinal) is int
              and returned==r,"returned receipt mismatch")
    audit = verified_audit(root,session,r.head)
    l.require(len(audit.records)==s.steps+1 and audit.records[-1]==r,"audited record mismatch")
    return r

def offline_replay(root,session,expected_head):
    """Forensic model reconstruction only; cannot reopen a writer or resume."""
    root = Path(root).absolute()
    audited = verified_audit(root,session,expected_head)
    s = initial_model(session)
    updates = []
    for r in audited.records:
        # F02 audit returns a receipt summary; read the exact detached payload
        # only within this trusted adapter, never expose file paths to learner.
        path = root/j.RECEIPTS/f"{r.ordinal:04d}.json"
        j.private_file(path)
        l.require(path.stat().st_size<=j.MAX_RECEIPT_BYTES,"oversized receipt")
        raw = path.read_bytes()
        l.require(raw.endswith(b"\n"),"receipt format")
        data = j.parse_canonical(raw[:-1].decode("ascii"))
        l.require(type(data) is dict and set(data)=={"schema","scope","payload","head"},
                  "wrong receipt shape")
        payload = data["payload"]
        l.require(type(payload) is dict and set(payload)=={"intent","after"},"wrong payload shape")
        actual = payload["intent"]
        l.require(type(actual) is dict,"wrong intent shape")
        i,expected_r = expected(s,session,actual.get("before"),actual.get("action"),payload["after"])
        l.require(expected_r==r and raw==j.receipt_bytes({"intent":i.data(),"after":r.after},r.head),
                  "replay receipt mismatch")
        s,response = l.handle(s,l.committed_frame(s,r.ordinal,i.action,i.before,r.after,r.intent_id,r.head))
        updates.append(response)
    l.require(s.head==expected_head and verified_audit(root,session,expected_head)==audited,
              "replay source changed")
    return s,tuple(updates)

class SyntheticController:
    """One trusted in-process development adapter. No environment dispatch."""
    def __init__(self):
        raise l.Hold("fresh synthetic creation required")

    @classmethod
    def create(cls,root,session):
        state = initial_model(session)
        root = Path(root).absolute()
        writer = j.SyntheticJournal.create(root,session)
        self = object.__new__(cls)
        self._root,self._session,self._writer = root,session,writer
        self._state,self._pending,self._held,self._closed = state,None,False,False
        return self

    @property
    def state(self):
        return self._state

    @property
    def held(self):
        return self._held

    def _active(self):
        l.require(not self._held and not self._closed,"controller held or closed")

    def _stop(self):
        self._held=True
        self._writer.interrupt()

    def synthetic_prepare(self,before):
        try:
            self._active()
            s=self._state
            l.require(self._pending is None,"pending proposal")
            a=verified_audit(self._root,self._session,s.head)
            l.require(len(a.records)==s.steps,"model/journal count mismatch")
            unchanged,reply=l.handle(s,l.proposal_frame(s,before))
            expected_reply=l.encode(l.propose(s,before))
            l.require(unchanged is s and reply==expected_reply,"invalid proposal reply")
            decision=l.decode(reply)
            i=self._writer.prepare(decision["action"],before)
            expected_i=j.make_intent(j.manifest(self._session),s.steps+1,s.head,decision["action"],before)
            l.require(type(i) is j.Intent and j.canonical(i.data())==j.canonical(expected_i.data()),
                      "journal intent mismatch")
            self._pending=i
            return reply
        except BaseException:
            self._stop()
            raise

    def synthetic_confirm(self,after):
        try:
            self._active()
            l.require(self._pending is not None,"no prepared synthetic intent")
            s,i=self._state,self._pending
            r=self._writer.confirm(i,after)
            r=checked_receipt(s,self._root,self._session,i,after,r)
            frame=l.committed_frame(s,r.ordinal,i.action,i.before,r.after,r.intent_id,r.head)
            updated,response=l.handle(s,frame)
            # Do not publish a model state until independently reconstructed
            # from the now durable journal and matching exact update response.
            replay,updates=offline_replay(self._root,self._session,r.head)
            l.require(updated==replay and updates[-1]==response,"model/replay mismatch")
            self._state,self._pending=updated,None
            return response
        except BaseException:
            self._stop()
            raise

    def interrupt(self):
        self._stop()

    def close(self):
        if not self._closed:
            self._stop()
            self._closed=True
            self._writer.close()

    def __enter__(self):
        self._active()
        return self

    def __exit__(self,*args):
        self.close()

