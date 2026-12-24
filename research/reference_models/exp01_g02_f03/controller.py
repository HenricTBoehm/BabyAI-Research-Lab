"""One real, local synthetic journal commit; one isolated update; no runner."""
import hashlib
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import types

BASE=Path(__file__).resolve().parent
F02=BASE.parent/"exp01_g02_f02"/"controller.py"
JOURNAL=BASE.parent/"exp01_g01_f02"/"journal.py"
PINS={
    F02:"3f50d57290e8efb046cd10af31592123d574282c856e65a89039f9385ac2ed83",
    JOURNAL:"4cdf2bce418a0a8d0e5b1d92dfa6ea7802c4cde377583ab7c16299da7b92a60d",
    BASE/"protocol.py":"b28461e347342a069aaaecfb9a3661f93b3799bef10141a19ef9cce7f7abb1ba",
    BASE/"worker.py":"27d9456fdde576719833fe838d7cf13cb40392f6791b3c1e9b80029a842ea1a5",
}
class Hold(RuntimeError): pass
def require(ok,msg):
    if not ok: raise Hold(msg)
def launch(*args,**kwargs):
    raise Hold("EXP-G03 NOT AUTHORIZED; no exploration or pilot launch")
def pinned():
    data={}
    for path,sha in PINS.items():
        raw=path.read_bytes()
        require(hashlib.sha256(raw).hexdigest()==sha,"source pin mismatch: "+path.name)
        data[path]=raw
    return data
def load(path,data,name):
    mod=types.ModuleType(name); mod.__file__=str(path); sys.modules[name]=mod
    exec(compile(data[path],str(path),"exec"),mod.__dict__)
    return mod
def evidence_hash(j,root):
    j.layout(root)
    paths=[root/j.DB,root/j.RECEIPTS/"0001.json"]
    require(set(x.name for x in (root/j.RECEIPTS).iterdir())=={"0001.json"},"receipt count")
    for path in paths: j.private_file(path)
    return {str(path.relative_to(root)):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}

class CommitGate:
    """Trusted serial controller-side gate; no reopen writer, no retry.
    The transport token is not a pilot seed or independent custody anchor."""
    def __init__(self,j,p,root,token):
        self.j,self.p,self.root,self.token=j,p,Path(root),token
        self.session=p.journal_session(token)
        self.req=p.request(token)
        self.state="NEW"
        self.snapshot=None
        self.accepted=None
        self.MAX_FRAME=p.MAX_FRAME
    def hold(self):
        self.state="HOLD"
    def _audit(self):
        j,p=self.j,self.p
        expect=self.req
        i=expect["payload"]["intent"]
        expected=j.Receipt(1,i["manifest"],i["identity"],i["prior_head"],"marked",expect["head"])
        result=j.audit(self.root,self.session,expected_head=expect["head"])
        require(result.status=="VERIFIED-LOCAL-SYNTHETIC" and result.head==expect["head"]
                and len(result.records)==1 and result.records[0]==expected,"actual journal not confirmed")
        # Independent exact detached receipt binding, not merely a returned Receipt.
        raw=(self.root/j.RECEIPTS/"0001.json").read_bytes()
        require(raw==j.receipt_bytes(expect["payload"],expect["head"]),"receipt bytes mismatch")
        snap=evidence_hash(j,self.root)
        require(self.snapshot is None or snap==self.snapshot,"journal bytes changed")
        return snap
    def commit(self):
        try:
            require(self.state=="NEW","commit already attempted")
            self.state="COMMITTING"
            j=self.j
            i=self.req["payload"]["intent"]
            require(j.manifest(self.session)==self.p.manifest(self.token),"manifest disagreement")
            with j.SyntheticJournal.create(self.root,self.session) as writer:
                intent=writer.prepare("observe","plain")
                require(j.canonical(intent.data()).encode("ascii")==self.p.canonical(i),"intent disagreement")
                receipt=writer.confirm(intent,"marked")
                expected=j.Receipt(1,i["manifest"],i["identity"],i["prior_head"],"marked",self.req["head"])
                require(type(receipt) is j.Receipt and type(receipt.ordinal) is int and receipt==expected,"return disagreement")
            # Writer closed. Fresh read-only SQLite audit with independently derived head.
            self.snapshot=self._audit()
            self.state="COMMITTED"
        except BaseException:
            self.hold(); raise
    def request(self,token):
        try:
            require(self.state=="COMMITTED" and token==self.token,"request without confirmed commit")
            self._audit()
            return self.p.request(token)
        except BaseException:
            self.hold(); raise
    def encode(self,value): return self.p.encode(value)
    def digest(self,value): return self.p.digest(value)
    def authorize_send(self):
        try:
            require(self.state=="COMMITTED","send already attempted or not committed")
            self._audit()
            self.state="ISSUED"
        except BaseException:
            self.hold(); raise
    def verify_response(self,raw,req):
        try:
            require(self.state=="ISSUED" and self.p.canonical(req)==self.p.canonical(self.req),"response without issue")
            self.p.verify_response(raw,req)
            self._audit()
            self.accepted=hashlib.sha256(raw).hexdigest()
            self.state="RESULT"
        except BaseException:
            self.hold(); raise
    def complete(self):
        try:
            require(self.state=="RESULT" and self.accepted is not None,"no verified response")
            self._audit()
            self.state="COMPLETE"
        except BaseException:
            self.hold(); raise

class ReadyGate:
    """F02 transport calls validate_report immediately before its only write."""
    def __init__(self,r,gate):
        self.r,self.gate=r,gate
        self.MARKERS=r.MARKERS
    def validate_report(self,code,stdout):
        self.r.validate_report(code,stdout)
        self.gate.authorize_send()

def verify():
    sources=pinned()
    p=load(BASE/"protocol.py",sources,"_g03_protocol")
    j=load(JOURNAL,sources,"_g03_journal")
    f=load(F02,sources,"_g03_f02")
    fp=f.pinned()
    a=f.load(f.R01,fp,"_g03_r01")
    gp=a.pinned_sources()
    g=a.load_g02(gp)
    prior=g.pinned_sources()
    r=g.load_r01(prior)
    r.requirements()
    outer=[os.readlink("/proc/self/ns/"+k) for k in r.NAMESPACES]
    adapter=a.StageRuntime(r)
    with tempfile.TemporaryDirectory(prefix="exp-g02-f03-stage-") as work:
        base=Path(work); root=base/"root"; root.mkdir()
        canary=base/"outside-canary"; canary.write_bytes(b"synthetic outside marker")
        pairs=g.runtime_sources(r,r.pinned_prefix())
        hashes=g.stage(adapter,root,pairs,prior,sources[BASE/"worker.py"])
        g.write_source(root/"protocol.py",sources[BASE/"protocol.py"])
        staged=f.inventory(root)
        for name,sha in adapter.accepted: print("ELF NO-NEEDED VERIFIED",name,sha)
        print("STATIC-EXTENSION VERIFIED COUNT",len(adapter.accepted))
        # Deliberately retain private synthetic evidence on success or HOLD.
        evidence=Path(tempfile.mkdtemp(prefix="exp-g02-f03-evidence-",dir="/tmp"))
        print("SYNTHETIC EVIDENCE DIRECTORY",evidence,flush=True)
        gate=CommitGate(j,p,evidence/"journal",secrets.token_hex(32))
        try:
            gate.commit()
            print("JOURNAL HEAD SHA256",gate.req["head"],flush=True)
            with tempfile.TemporaryFile() as filt:
                r.create_filter(filt.fileno())
                proc=subprocess.Popen(r.command(root,filt.fileno(),outer,canary),
                    env=r.CLEAN,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                    pass_fds=(filt.fileno(),),close_fds=True,preexec_fn=r.limits,
                    start_new_session=True,bufsize=0)
                try:
                    pre,digest=f.exchange(proc,gate,ReadyGate(r,gate),gate.token)
                finally:
                    f.cleanup(proc)
            require(staged==f.inventory(root) and r.source_inventory(pairs)==hashes
                    and pinned()==sources and f.pinned()==fp and a.pinned_sources()==gp
                    and g.pinned_sources()==prior and canary.read_bytes()==b"synthetic outside marker",
                    "source or staged evidence changed")
            gate.complete()
        except BaseException:
            gate.hold()
            print("G02-F03 evidence retained; no retry or automatic resume",file=sys.stderr)
            raise
        print("".join(pre),end="")
        print("PASS actual-closed-journal-commit-and-receipt")
        print("PASS commit-rechecked-before-send")
        print("PASS one-bound-isolated-update")
        print("PASS exact-independent-model-and-response")
        print("PASS clean-eof-and-exit")
        print("PASS unchanged-journal-and-staged-inventories")
        print("JOURNAL SESSION",gate.session)
        for name,sha in sorted(gate.snapshot.items()): print("JOURNAL FILE SHA256",sha,name)
        print("REQUEST SHA256",digest)
        print("RESPONSE FRAME SHA256",gate.accepted)
        print("MODEL SHA256",p.model_hash(gate.req,True))
        print("RUNTIME-SOURCE INVENTORY SHA256",r.inventory_digest(hashes),"files",len(hashes))
        print("STAGED-ROOT INVENTORY SHA256",r.inventory_digest(staged),"files",len(staged))
        print("G02-F03 SYNTHETIC COMMIT-BOUND LEARNING PROBE PASS; EXP-G03 NOT AUTHORIZED")

def main():
    if sys.argv[1:]!=["--verify-development-only"]:
        print("EXP-G03 NOT AUTHORIZED; use only --verify-development-only",file=sys.stderr)
        return 2
    try: verify()
    except Exception as exc:
        print("G02-F03 HOLD: "+str(exc),file=sys.stderr)
        return 2
    return 0
if __name__=="__main__": sys.exit(main())
