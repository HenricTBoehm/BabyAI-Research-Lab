"""Fixed scripted multi-step synthetic qualification; no exploration runner."""
import hashlib,os,signal,subprocess,sys,tempfile,time,types
from pathlib import Path
import secrets
BASE=Path(__file__).resolve().parent
F04=BASE.parent/"exp01_g02_f04"/"controller.py"
FIXTURE=BASE.parent/"exp01_g01"/"fixture.py"
PINS={F04:"f508ffac28e96ff70109614ad55b78ff89f07d4efd6f156fca3284e42b4717e3",
      FIXTURE:"848bbd1b966ffedf5095c4b4cafbc2f10080a19ad7af4fdae0d6fb3ed586c1ed",
      BASE/"protocol.py":"0a17030f1c8477c989182554090a3e5bdb3eea4a6bf93a1691cbcf036ea18b0e",
      BASE/"worker.py":"258f42cbc441e153e5188b87db6ece5bc2f38db5c9cb3ccaae67ccb8d199fc5a"}
class Hold(RuntimeError): pass
def require(ok,msg):
    if not ok: raise Hold(msg)
def launch(*args,**kwargs): raise Hold("EXP-G03 NOT AUTHORIZED; no exploration or pilot")
def pinned():
    data={}
    for path,sha in PINS.items():
        raw=path.read_bytes(); require(hashlib.sha256(raw).hexdigest()==sha,"source pin mismatch: "+path.name); data[path]=raw
    return data
def load(path,data,name):
    mod=types.ModuleType(name); mod.__file__=str(path); sys.modules[name]=mod
    exec(compile(data[path],str(path),"exec"),mod.__dict__); return mod
def size(root):
    total=0
    for path in root.rglob("*"):
        require(not path.is_symlink(),"unexpected symlink")
        if path.is_file(): total+=path.stat().st_size
    return total
def write_new(j,path,raw,limit=8192):
    require(type(raw) is bytes and len(raw)<=limit,"artifact bound")
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        view=memoryview(raw)
        while view:
            n=os.write(fd,view); require(n>0,"short write"); view=view[n:]
        os.fsync(fd)
    finally: os.close(fd)
    j.fsync_dir(path.parent)
    require(path.read_bytes()==raw,"artifact readback")
def validate_script(fixture,p):
    """Static trace legality by table lookup only; never call transition kernel."""
    require(fixture.validate_fixture()["all_locations_structurally_reachable"],"fixture")
    state=0
    for before,action,after in p.SCRIPT:
        require(before==fixture._OBSERVATIONS[state],"script before mismatch")
        if action=="explore": state=fixture._EXPLORE[state]
        elif action=="switch": state=fixture._SWITCH[state]
        else: require(action=="observe","script action")
        require(after==fixture._OBSERVATIONS[state],"script after mismatch")
    require(len(p.SCRIPT)==8,"script limit")

class Session:
    def __init__(self,j,p,root,token,deadline,binding):
        self.j,self.p,self.root,self.token,self.deadline,self.binding=j,p,root,token,deadline,binding
        self.jroot=root/"journal"; self.session=p.session(token)
        self.attempts=self.completed=0; self.state="NEW"; self.n=0; self.anchors={}
        self.head=p.digest(["F02-GENESIS",p.manifest(token)])
        self.manifest_bytes=(root/"session-manifest.json").read_bytes()
        require(hashlib.sha256(self.manifest_bytes).hexdigest()==binding,"manifest anchor")
    def check(self):
        require(self.state!="HOLD" and time.monotonic()<self.deadline,"session held/deadline")
        require(size(self.root)<=self.p.OUTPUT,"retained output limit")
        require((self.root/"session-manifest.json").read_bytes()==self.manifest_bytes,"manifest changed")
    def check_prior_checkpoints(self):
        for k,anchor in self.anchors.items():
            path=self.root/f"checkpoint-{k:02d}.json"
            self.j.private_file(path)
            require(path.stat().st_size<=8192 and hashlib.sha256(path.read_bytes()).hexdigest()==anchor,"prior checkpoint changed")
    def reserve(self):
        self.check(); require(size(self.root)+2*1024*1024<=self.p.OUTPUT,"insufficient output reserve")
    def audit(self):
        self.check(); j,p=self.j,self.p
        a=j.audit(self.jroot,self.session,expected_head=self.head)
        expected=p.records(self.token,self.n)
        require(a.status=="VERIFIED-LOCAL-SYNTHETIC" and len(a.records)==self.n and a.head==self.head,"journal audit")
        for k,((payload,head),receipt) in enumerate(zip(expected,a.records),1):
            i=payload["intent"]
            require(receipt==j.Receipt(k,i["manifest"],i["identity"],i["prior_head"],payload["after"],head),"receipt binding")
            path=self.jroot/j.RECEIPTS/f"{k:04d}.json"
            require(path.read_bytes()==j.receipt_bytes(payload,head),"receipt bytes")
        return a
    def begin(self):
        self.reserve(); require(self.state in ("READY",) and self.attempts<self.p.MAX_ATTEMPTS,"attempt cap/state")
        self.audit(); self.check_prior_checkpoints()
        self.attempts+=1; self.state="ATTEMPT"
        write_new(self.j,self.root/f"attempt-{self.attempts:02d}.json",self.p.canonical({"attempt":self.attempts,"prior_head":self.head,"scope":self.p.SCOPE})+b"\n")
    def commit(self,writer,action):
        self.reserve(); require(self.state=="ATTEMPT" and self.attempts==self.n+1,"commit phase")
        before,expected,after=self.p.SCRIPT[self.n]
        require(type(action) is str and action==expected,"scripted proposal disagreement")
        self.audit()
        payload,head=self.p.records(self.token,self.n+1)[-1]
        i=writer.prepare(action,before)
        require(self.p.canonical(i.data())==self.p.canonical(payload["intent"]),"intent mismatch")
        got=writer.confirm(i,after)
        x=payload["intent"]
        require(type(got) is self.j.Receipt and got==self.j.Receipt(self.n+1,x["manifest"],x["identity"],x["prior_head"],after,head),"receipt mismatch")
        self.n+=1; self.head=head; self.audit(); self.state="COMMITTED"
    def checkpoint_bytes(self):
        self.audit()
        model,_=self.p.reference(self.token,self.n)
        return self.p.canonical({"schema":"EXP-G02-F05-R01-CHECKPOINT","binding":self.binding,"head":self.head,
                                "ordinal":self.n,"model":model,"model_sha256":self.p.digest(model)})+b"\n"
    def finish_step(self,accepted):
        self.reserve(); require(self.state=="COMMITTED" and self.n==self.completed+1,"update phase")
        req=self.p.request(self.token,self.binding,self.n,"VERIFY-PREFIX")
        require(accepted==hashlib.sha256(self.p.encode(self.p.expected(req))).hexdigest(),"unverified response")
        raw=self.checkpoint_bytes()
        path=self.root/f"checkpoint-{self.n:02d}.json"
        write_new(self.j,path,raw)
        self.audit(); require(path.read_bytes()==self.checkpoint_bytes(),"checkpoint changed")
        self.anchors[self.n]=hashlib.sha256(raw).hexdigest()
        self.completed+=1; self.state="READY"
    def hold(self): self.state="HOLD"

class Gate:
    def __init__(self,s,kind):
        self.s=s; self.p=s.p; self.MAX_FRAME=self.p.MAX_FRAME
        self.req=self.p.request(s.token,s.binding,s.n,kind); self.issued=False; self.accepted=None
        require((kind=="PROPOSE" and s.state=="ATTEMPT") or (kind=="VERIFY-PREFIX" and s.state in ("COMMITTED","FINAL-REPLAY")),"gate state")
    def request(self,token):
        require(token==self.s.token and not self.issued,"foreign/repeated request"); self.s.audit(); return self.req
    def encode(self,v): return self.p.encode(v)
    def digest(self,v): return self.p.digest(v)
    def authorize_send(self):
        require(not self.issued,"duplicate issue"); self.s.audit(); self.s.check_prior_checkpoints(); self.issued=True
    def verify_response(self,raw,req):
        require(self.issued and self.accepted is None and self.p.canonical(req)==self.p.canonical(self.req),"response phase")
        self.p.verify_response(raw,req); self.s.audit(); self.accepted=hashlib.sha256(raw).hexdigest()

class Harness:
    def __init__(self):
        self.src=pinned(); self.p=load(BASE/"protocol.py",self.src,"_f05_protocol")
        self.fixture=load(FIXTURE,self.src,"_f05_fixture")
        self.old=load(F04,self.src,"_f05_f04"); self.h=self.old.Harness()
        self.j=self.h.j; self.r=self.h.r; self.g=self.h.g; self.f=self.h.f
        validate_script(self.fixture,self.p)
    def run(self,s,kind,stage):
        s.audit(); gate=Gate(s,kind); h=self.h; r=self.r; f=self.f
        root,canary,pairs,hashes,staged=stage
        outer=[os.readlink("/proc/self/ns/"+k) for k in r.NAMESPACES]
        obs=self.old.ObservedTree()
        try:
            with tempfile.TemporaryFile() as filt:
                r.create_filter(filt.fileno())
                proc=subprocess.Popen(r.command(root,filt.fileno(),outer,canary),
                    env=r.CLEAN,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                    pass_fds=(filt.fileno(),),close_fds=True,preexec_fn=r.limits,
                    start_new_session=True,bufsize=0)
                try:
                    obs.capture(proc)
                    remaining=s.deadline-time.monotonic(); require(remaining>0,"deadline")
                    pre,_=f.exchange(proc,gate,h.c.ReadyGate(r,gate),s.token,timeout=min(20,remaining))
                finally: f.cleanup(proc)
                obs.verify_exit()
            require(f.inventory(root)==staged and r.source_inventory(pairs)==hashes
                    and canary.read_bytes()==b"synthetic outside marker","stage changed")
            h.sources_unchanged(); require(pinned()==self.src,"source changed")
            s.audit(); require(gate.accepted is not None,"missing verified response")
            print("PASS isolated-prefix",kind,s.n,"pidfds-exited",len(obs.fds),flush=True)
            return gate.accepted,self.p.expected(gate.req)["action"]
        except BaseException: s.hold(); raise
        finally: obs.close()
    def qualify(self,root,deadline):
        p,j,r,g,h=self.p,self.j,self.r,self.g,self.h
        r.requirements()
        token=secrets.token_hex(32) # identity only; no RNG for fixture/policy
        # exact source bytes from the transitive pinned chain, plus selected fixture
        allsrc={}
        for d in (self.src,h.src,h.cs,h.fp,h.gp,h.prior): allsrc.update(d)
        with tempfile.TemporaryDirectory(prefix="exp-f05-r01-stage-") as work:
            base=Path(work); stagedroot=base/"root"; stagedroot.mkdir()
            canary=base/"outside-canary"; canary.write_bytes(b"synthetic outside marker")
            pairs=g.runtime_sources(r,r.pinned_prefix()); adapter=h.a.StageRuntime(r)
            hashes=g.stage(adapter,stagedroot,pairs,h.prior,self.src[BASE/"worker.py"])
            g.write_source(stagedroot/"protocol.py",self.src[BASE/"protocol.py"])
            staged=self.f.inventory(stagedroot)
            for name,sha in adapter.accepted: print("ELF NO-NEEDED VERIFIED",name,sha)
            print("STATIC-EXTENSION VERIFIED COUNT",len(adapter.accepted),flush=True)
            manifest={"scope":p.SCOPE,"session":p.session(token),"identity":token,"seed":None,
                      "fixture":self.fixture.FIXTURE_ID,"script_sha256":p.digest(p.SCRIPT),
                      "policy":p.POLICY,"limits":{"attempts":8,"completed":8,"wall_seconds":120,"learner_ram":p.RAM,"retained_bytes":p.OUTPUT},
                      "source_sha256":{str(k.relative_to(BASE.parent)):hashlib.sha256(v).hexdigest() for k,v in allsrc.items()},
                      "controller_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                      "runtime_sha256":r.inventory_digest(hashes),"staged_sha256":r.inventory_digest(staged)}
            raw=p.canonical(manifest)+b"\n"; write_new(j,root/"session-manifest.json",raw)
            s=Session(j,p,root,token,deadline,hashlib.sha256(raw).hexdigest())
            stage=(stagedroot,canary,pairs,hashes,staged)
            try:
                s.reserve()
                with j.SyntheticJournal.create(s.jroot,s.session) as writer:
                    s.state="READY"
                    for _ in p.SCRIPT:
                        s.begin(); _,action=self.run(s,"PROPOSE",stage)
                        s.commit(writer,action)
                        accepted,_=self.run(s,"VERIFY-PREFIX",stage)
                        s.finish_step(accepted)
                require(s.attempts==s.completed==s.n==8,"step count")
                # All historical checkpoints checked against their independently derived states.
                for k in range(1,9):
                    model,_=p.reference(token,k)
                    raw=p.canonical({"schema":"EXP-G02-F05-R01-CHECKPOINT","binding":s.binding,"head":model["head"],
                                     "ordinal":k,"model":model,"model_sha256":p.digest(model)})+b"\n"
                    require((root/f"checkpoint-{k:02d}.json").read_bytes()==raw,"historical checkpoint mismatch")
                s.state="FINAL-REPLAY"; accepted,_=self.run(s,"VERIFY-PREFIX",stage)
                require((root/"checkpoint-08.json").read_bytes()==s.checkpoint_bytes(),"final checkpoint disagreement")
                s.audit(); s.state="COMPLETE"
                write_new(j,root/"terminal-candidate.json",p.canonical({"scope":p.SCOPE,"status":"CHILD-SYNTHETIC-COMPLETE-NOT-SUPERVISOR-ACCEPTED","attempts":8,"completed":8,
                          "head":s.head,"response_sha256":accepted,"manifest_sha256":s.binding})+b"\n")
                s.check()
                print("PASS eight-scripted-attempts-eight-commits")
                print("PASS eight-bound-checkpoints-fresh-final-prefix")
                print("MANIFEST SHA256",s.binding)
                print("JOURNAL HEAD SHA256",s.head)
                print("FINAL CHECKPOINT SHA256",hashlib.sha256((root/"checkpoint-08.json").read_bytes()).hexdigest())
                print("RUNTIME-SOURCE INVENTORY SHA256",r.inventory_digest(hashes),"files",len(hashes))
                print("STAGED-ROOT INVENTORY SHA256",r.inventory_digest(staged),"files",len(staged))
                print("RETAINED BYTES",size(root),flush=True)
            except BaseException:
                s.hold(); raise

def supervise(h,root,seconds=120):
    """Separate host watchdog; no automatic retry. Scope: trusted fixed test.
    Polling cap is not a filesystem quota or general hostile process containment."""
    deadline=time.monotonic()+seconds
    pid=os.fork()
    if pid==0:
        try:
            os.setsid()
            h.qualify(root,deadline)
            sys.stdout.flush(); sys.stderr.flush(); os._exit(0)
        except BaseException as exc:
            print("F05-R01 CHILD HOLD:",exc,file=sys.stderr,flush=True); os._exit(2)
    fd=os.pidfd_open(pid,0)
    reaped=False
    try:
        while True:
            n,status=os.waitpid(pid,os.WNOHANG)
            if n:
                reaped=True
                require(os.WIFEXITED(status) and os.WEXITSTATUS(status)==0,"qualification child failed")
                require(time.monotonic()<=deadline and size(root)<=h.p.OUTPUT,"session limit")
                return
            require(time.monotonic()<deadline and size(root)<=h.p.OUTPUT,"external session limit")
            time.sleep(.025)
    except BaseException:
        # Capture descendants before killing root; pinned bwrap uses die-with-parent.
        # This is bounded snapshot cleanup, not general cgroup enforcement.
        tracked=[]
        try:
            for child in h.old.tree(pid) if not reaped and not h.old.exited(fd) else ():
                if child!=pid:
                    try: tracked.append(os.pidfd_open(child,0))
                    except ProcessLookupError: pass
        except Exception: pass
        try:
            for target in [fd]+tracked:
                try:
                    if not h.old.exited(target): signal.pidfd_send_signal(target,signal.SIGKILL)
                except ProcessLookupError: pass
            until=time.monotonic()+3
            while time.monotonic()<until:
                try: n,_=os.waitpid(pid,os.WNOHANG)
                except ChildProcessError: n=pid
                if n and all(h.old.exited(x) for x in tracked): break
                time.sleep(.02)
        finally:
            for x in tracked: os.close(x)
        raise
    finally: os.close(fd)

def verify():
    h=Harness(); h.r.requirements()
    # Retained outside repository; no existing session adopted.
    root=Path(tempfile.mkdtemp(prefix="exp-f05-r01-evidence-",dir="/tmp"))
    print("SYNTHETIC EVIDENCE DIRECTORY",root,flush=True)
    supervise(h,root)
    candidate=root/"terminal-candidate.json"
    h.j.private_file(candidate)
    raw=candidate.read_bytes()
    require(len(raw)<=8192 and size(root)+8192<=h.p.OUTPUT,"terminal evidence bound")
    write_new(h.j,root/"supervisor-acceptance.json",h.p.canonical({"scope":h.p.SCOPE,
              "status":"SYNTHETIC-ONLY","child_terminal_sha256":hashlib.sha256(raw).hexdigest()})+b"\n")
    print("PASS external-watchdog-completion",flush=True)
    print("F05-R01 FIXED SYNTHETIC INTEGRATION PASS; EXP-G03 NOT AUTHORIZED")
def main():
    if sys.argv[1:]!=["--verify-development-only"]:
        print("EXP-G03 NOT AUTHORIZED; use only --verify-development-only",file=sys.stderr); return 2
    try: verify()
    except Exception as exc:
        print("F05-R01 HOLD:",exc,file=sys.stderr); return 2
    return 0
if __name__=="__main__": sys.exit(main())
