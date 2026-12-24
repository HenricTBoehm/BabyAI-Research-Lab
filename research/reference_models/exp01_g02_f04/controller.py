"""F04-A/B fixed synthetic development harness; no operational resume path."""
import hashlib
import os
from pathlib import Path
import secrets
import select
import signal
import subprocess
import sys
import tempfile
import time
import types

BASE=Path(__file__).resolve().parent
F03=BASE.parent/"exp01_g02_f03"/"controller.py"
PINS={
    F03:"57844ae4178c0eb89057c5bb0103b3b042d3bc61107dda656236fbf9728ca37e",
    BASE/"checkpoint.py":"6ac1a9c6e3ca94e5fb4c1cd53e55a4c93ebca5f6d3690916c631d6090508e3ff",
    BASE/"fault_worker.py":"9498d869f48336781e142e571b9f89d6701f746d39090c47321760e71e8f326b",
}
FAULTS={"before-ready":("COMMITTED","exchange deadline exceeded"),
        "after-ready":("ISSUED","exchange deadline exceeded"),
        "after-result":("RESULT","exchange deadline exceeded"),
        "wrong-result":("HOLD","response disagreement"),
        "nonzero":("RESULT","child nonzero exit")}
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

def tree(root):
    """Bounded host procfs PPid snapshot, portable across procfs views."""
    parents={}
    for path in Path("/proc").iterdir():
        if not path.name.isdigit(): continue
        require(len(parents)<32768,"host procfs snapshot bound")
        try:
            status=dict(line.split(":",1) for line in (path/"status").read_text().splitlines() if ":" in line)
            parents[int(path.name)]=int(status["PPid"])
        except (FileNotFoundError,ProcessLookupError,PermissionError): continue
    seen={root}
    while True:
        extra={pid for pid,parent in parents.items() if parent in seen}-seen
        if not extra: return seen
        seen.update(extra)
        require(len(seen)<=16,"unexpected process tree")

def exited(fd):
    poll=select.poll(); poll.register(fd,select.POLLIN)
    return bool(poll.poll(0))

class ObservedTree:
    """Host pidfds bind exact observed process identities, not reusable PIDs."""
    def __init__(self): self.fds={}; self.leaf=None
    def capture(self,proc):
        deadline=time.monotonic()+3
        while time.monotonic()<deadline:
            for pid in tree(proc.pid):
                if pid not in self.fds:
                    try: self.fds[pid]=os.pidfd_open(pid,0)
                    except ProcessLookupError: continue
                try: cmd=Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
                except FileNotFoundError: continue
                if cmd[:1]==[b"/runtime/bin/python3.12"] and b"/probe.py" in cmd and not exited(self.fds[pid]):
                    try:
                        status=dict(line.split(":",1) for line in Path(f"/proc/{pid}/status").read_text().splitlines() if ":" in line)
                    except FileNotFoundError: continue
                    require(status["NSpid"].split()[-1]=="1","leaf not PID namespace init")
                    self.leaf=pid
            if self.leaf is not None:
                require(proc.pid in self.fds and len(self.fds)>=2,"incomplete observed tree")
                return
            require(proc.poll() is None,"launcher exited before leaf observation")
            time.sleep(.01)
        raise Hold("isolated leaf not observed")
    def verify_exit(self):
        require(self.leaf is not None,"missing isolated leaf")
        deadline=time.monotonic()+3
        while time.monotonic()<deadline:
            if all(exited(fd) for fd in self.fds.values()): return
            time.sleep(.01)
        raise Hold("observed process still live after launcher cleanup")
    def close(self):
        # Safety cleanup on any failed qualification, never a successful proof.
        for fd in self.fds.values():
            try:
                if not exited(fd): signal.pidfd_send_signal(fd,signal.SIGKILL)
            except ProcessLookupError: pass
            finally: os.close(fd)
        self.fds.clear()

def before_ready_timeout(proc,r):
    """Observe full kernel report before proving the withheld READY timeout.
    Never write to stdin. No request construction or gate issue."""
    deadline=time.monotonic()+2
    buf=bytearray(); validated=False
    out,err=proc.stdout,proc.stderr
    for stream in (out,err): os.set_blocking(stream.fileno(),False)
    while True:
        t=deadline-time.monotonic()
        if t<=0:
            require(validated and proc.poll() is None,"before-ready fault not established")
            raise Hold("exchange deadline exceeded")
        ready,_,_=select.select([out,err],[],[],t)
        if not ready: continue
        for stream in ready:
            data=os.read(stream.fileno(),4096)
            require(data and stream is out,"premature EOF or stderr before READY")
            buf.extend(data)
            require(len(buf)<=65536 and not validated,"unexpected pre-READY output")
            if b"F01 SYNTHETIC PROBE COMPLETE\n" in buf:
                r.validate_report(0,bytes(buf).decode("ascii"))
                validated=True
                print("PASS F04-A complete-kernel-report-before-withheld-ready")

class Harness:
    def __init__(self):
        self.src=pinned()
        self.c=load(F03,self.src,"_f04_f03")
        self.cp=load(BASE/"checkpoint.py",self.src,"_f04_cp")
        c=self.c; self.cs=c.pinned()
        self.p=c.load(c.BASE/"protocol.py",self.cs,"_f04_protocol")
        self.j=c.load(c.JOURNAL,self.cs,"_f04_journal")
        self.f=c.load(c.F02,self.cs,"_f04_f02")
        f=self.f; self.fp=f.pinned()
        self.a=f.load(f.R01,self.fp,"_f04_r01")
        a=self.a; self.gp=a.pinned_sources()
        self.g=a.load_g02(self.gp); self.prior=self.g.pinned_sources()
        self.r=self.g.load_r01(self.prior)
    def sources_unchanged(self):
        require(pinned()==self.src and self.c.pinned()==self.cs and self.f.pinned()==self.fp
                and self.a.pinned_sources()==self.gp and self.g.pinned_sources()==self.prior,"source pins changed")
    def run(self,gate,mode=None):
        require(mode is None or mode in FAULTS,"unknown fixed fault")
        r,g,f=self.r,self.g,self.f
        adapter=self.a.StageRuntime(r)
        with tempfile.TemporaryDirectory(prefix="exp-g02-f04-stage-") as work:
            base=Path(work); root=base/"root"; root.mkdir()
            canary=base/"outside-canary"; canary.write_bytes(b"synthetic outside marker")
            outer=[os.readlink("/proc/self/ns/"+k) for k in r.NAMESPACES]
            pairs=g.runtime_sources(r,r.pinned_prefix())
            worker=self.cs[self.c.BASE/"worker.py"] if mode is None else self.src[BASE/"fault_worker.py"]
            hashes=g.stage(adapter,root,pairs,self.prior,worker)
            g.write_source(root/"protocol.py",self.cs[self.c.BASE/"protocol.py"])
            if mode is not None: g.write_source(root/"fault-mode",mode.encode("ascii"))
            staged=f.inventory(root)
            for name,sha in adapter.accepted: print("ELF NO-NEEDED VERIFIED",name,sha)
            print("STATIC-EXTENSION VERIFIED COUNT",len(adapter.accepted))
            obs=ObservedTree(); failure=None; phase=None
            try:
                with tempfile.TemporaryFile() as filt:
                    r.create_filter(filt.fileno())
                    proc=subprocess.Popen(r.command(root,filt.fileno(),outer,canary),
                         env=r.CLEAN,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                         pass_fds=(filt.fileno(),),close_fds=True,preexec_fn=r.limits,
                         start_new_session=True,bufsize=0)
                    try:
                        obs.capture(proc)
                        try:
                            if mode=="before-ready":
                                before_ready_timeout(proc,r)
                            else:
                                pre,digest=f.exchange(proc,gate,self.c.ReadyGate(r,gate),gate.token,
                                                      timeout=2 if mode else f.TIMEOUT)
                        except Exception as exc:
                            phase=gate.state; failure=exc; gate.hold()
                    finally:
                        f.cleanup(proc)
                    obs.verify_exit()
                    require(proc.poll() is not None,"launcher not reaped")
                require(staged==f.inventory(root) and r.source_inventory(pairs)==hashes
                        and canary.read_bytes()==b"synthetic outside marker","staged evidence changed")
                self.sources_unchanged()
                gate._audit()
                print("OBSERVED PROCESS PIDFDS EXITED",len(obs.fds),"LEAF",obs.leaf)
                print("RUNTIME-SOURCE INVENTORY SHA256",r.inventory_digest(hashes),"files",len(hashes))
                print("STAGED-ROOT INVENTORY SHA256",r.inventory_digest(staged),"files",len(staged))
                if mode:
                    expected_phase,reason=FAULTS[mode]
                    require(failure is not None and phase==expected_phase and str(failure)==reason
                            and gate.state=="HOLD","wrong fault outcome: "+str((phase,failure)))
                    print("PASS F04-A",mode,"HOLD",phase,reason)
                    return
                if failure is not None: raise failure
                gate.complete()
                print("".join(pre),end="")
                print("PASS F04-B exact-bound-result-clean-eof-exit")
            except BaseException:
                gate.hold(); raise
            finally: obs.close()

def replay_gate(h,original,root,anchor):
    """New in-memory verifier, no journal writer, no new experience."""
    require(original.state=="COMPLETE","original exchange not complete")
    gate=h.c.CommitGate(h.j,h.p,root/"journal",original.token)
    gate.snapshot=dict(original.snapshot)
    h.cp.reopen(h.j,h.p,gate,root,anchor)
    # This permits only the explicitly requested fixed forensic reconstruction.
    gate.state="COMMITTED"
    return gate

def verify():
    h=Harness(); h.r.requirements()
    evidence=Path(tempfile.mkdtemp(prefix="exp-g02-f04-evidence-",dir="/tmp"))
    print("SYNTHETIC EVIDENCE DIRECTORY",evidence,flush=True)
    for mode in FAULTS:
        case=evidence/mode; case.mkdir(mode=0o700)
        gate=h.c.CommitGate(h.j,h.p,case/"journal",secrets.token_hex(32))
        gate.commit()
        h.run(gate,mode)
        require(gate.state=="HOLD" and set(x.name for x in case.iterdir())=={"journal"},"fault published checkpoint")
        print("PASS F04-A no-checkpoint-after-fault",mode)
    root=evidence/"checkpoint"; root.mkdir(mode=0o700)
    original=h.c.CommitGate(h.j,h.p,root/"journal",secrets.token_hex(32))
    original.commit()
    h.run(original)
    anchor=h.cp.publish(h.j,h.p,original,root)
    print("PASS F04-B exclusive-synced-checkpoint-publication")
    replay=replay_gate(h,original,root,anchor)
    h.run(replay)
    value=h.cp.reopen(h.j,h.p,replay,root,anchor)
    require(replay.accepted==original.accepted==value["response_sha256"] and replay.snapshot==original.snapshot,
            "replay evidence disagreement")
    print("PASS F04-B read-only-reopen-fresh-isolated-reconstruction")
    print("PASS F04-B same-journal-no-new-experience")
    print("JOURNAL SESSION",original.session)
    print("JOURNAL HEAD SHA256",original.req["head"])
    for name,sha in sorted(original.snapshot.items()): print("JOURNAL FILE SHA256",sha,name)
    print("CHECKPOINT SHA256",anchor)
    print("MODEL SHA256",value["model_sha256"])
    print("RESPONSE FRAME SHA256",replay.accepted)
    print("G02-F04-A/B SYNTHETIC DEVELOPMENT PROBE PASS; EXP-G03 NOT AUTHORIZED")

def main():
    if sys.argv[1:]!=["--verify-development-only"]:
        print("EXP-G03 NOT AUTHORIZED; use only --verify-development-only",file=sys.stderr)
        return 2
    try: verify()
    except Exception as exc:
        print("G02-F04 HOLD: "+str(exc),file=sys.stderr)
        return 2
    return 0
if __name__=="__main__": sys.exit(main())
