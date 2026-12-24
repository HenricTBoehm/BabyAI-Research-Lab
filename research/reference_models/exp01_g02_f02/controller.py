"""Fixed development-only anonymous-pipe exchange in pinned Linux sandbox."""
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
R01=BASE.parent/"exp01_g02_f01_r01"/"isolate_learner_r01.py"
PINS={
    R01:"77f8d9584d644458527e1f872dba4490916539fe612dd735d6df0e62ee74db88",
    BASE/"protocol.py":"96376fa46a8f12401b56f6bd0a89ee5c0fb841bdd650e6b86421738eb12f82b2",
    BASE/"worker.py":"70d9644d90c548636cf7fc2de4bded84b2f3c55098e5b8be225fc0c250b908e3",
}
TIMEOUT=20
OUTPUT_LIMIT=65536
READY=b"G02-F02 READY\n"
class Hold(RuntimeError):
    pass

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
    mod=types.ModuleType(name)
    mod.__file__=str(path)
    sys.modules[name]=mod
    exec(compile(data[path],str(path),"exec"),mod.__dict__)
    return mod

def exchange(proc,p,r,session,timeout=TIMEOUT):
    """Controller-only pipe reader. Absolute deadline includes EOF and exit.
    No unbounded communicate(), retry, persistent side effect, or second request.
    Caller owns process cleanup."""
    deadline=time.monotonic()+timeout
    def remaining():
        t=deadline-time.monotonic()
        require(t>0,"exchange deadline exceeded")
        return t
    req=p.request(session)
    request=p.encode(req)
    require(len(request)<=4096,"request exceeds atomic write bound")
    inp,out,err=proc.stdin,proc.stdout,proc.stderr
    for f in (inp,out,err): os.set_blocking(f.fileno(),False)
    channels={out.fileno():out,err.fileno():err}
    buffer=bytearray()
    pre=[]
    total=0
    phase="READY"
    while channels:
        ready,_,_=select.select(list(channels),[],[],remaining())
        require(bool(ready),"exchange deadline exceeded")
        for fd in ready:
            try: chunk=os.read(fd,4096)
            except BlockingIOError: continue
            if not chunk:
                del channels[fd]
                continue
            require(fd!=err.fileno(),"unexpected child stderr")
            total+=len(chunk)
            require(total<=OUTPUT_LIMIT,"child output limit")
            buffer.extend(chunk)
            while b"\n" in buffer:
                raw,_,rest=buffer.partition(b"\n")
                line=bytes(raw)+b"\n"
                buffer=bytearray(rest)
                require(len(line)<=p.MAX_FRAME+1,"line exceeds bound")
                if phase=="READY":
                    if line==READY:
                        require(not buffer,"premature response bytes")
                        r.validate_report(0,"".join(pre))
                        # No request is sent until the complete kernel evidence.
                        remaining()
                        require(os.write(inp.fileno(),request)==len(request),"short request write")
                        inp.close() # one record then EOF, no second message
                        phase="RESULT"
                    else:
                        require(len(pre)<len(r.MARKERS)+1,"extra readiness evidence")
                        pre.append(line.decode("ascii"))
                elif phase=="RESULT":
                    p.verify_response(line,req)
                    phase="DONE"
                    require(not buffer,"trailing response bytes")
                else:
                    raise Hold("extra response")
            require(len(buffer)<=p.MAX_FRAME,"unterminated oversized line")
            require(phase!="DONE" or not buffer,"trailing response bytes")
    require(not buffer and phase=="DONE","truncated or missing result")
    require(proc.wait(timeout=remaining())==0,"child nonzero exit")
    return pre, p.digest(req)

def cleanup(proc):
    # The outer launcher has its own process group; the pinned bubblewrap
    # --die-with-parent and PID namespace handle its isolated child.
    if proc.poll() is None:
        try: os.killpg(proc.pid,signal.SIGKILL)
        except ProcessLookupError: pass
        proc.wait(timeout=3)
    for stream in (proc.stdin,proc.stdout,proc.stderr):
        if stream is not None: stream.close()

def inventory(root):
    return {str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest()
            for f in root.rglob("*") if f.is_file()}

def verify():
    sources=pinned()
    p=load(BASE/"protocol.py",sources,"_f02_controller_protocol")
    a=load(R01,sources,"_f02_pinned_r01")
    gp=a.pinned_sources()
    g=a.load_g02(gp)
    prior=g.pinned_sources()
    r=g.load_r01(prior)
    r.requirements()
    outer=[os.readlink("/proc/self/ns/"+k) for k in r.NAMESPACES]
    adapter=a.StageRuntime(r)
    with tempfile.TemporaryDirectory(prefix="exp-g02-f02-") as work:
        base=Path(work); root=base/"root"; root.mkdir()
        canary=base/"outside-canary"; canary.write_bytes(b"synthetic outside marker")
        pairs=g.runtime_sources(r,r.pinned_prefix())
        hashes=g.stage(adapter,root,pairs,prior,sources[BASE/"worker.py"])
        g.write_source(root/"protocol.py",sources[BASE/"protocol.py"])
        staged=inventory(root)
        for name,sha in adapter.accepted:
            print("ELF NO-NEEDED VERIFIED",name,sha)
        print("STATIC-EXTENSION VERIFIED COUNT",len(adapter.accepted))
        with tempfile.TemporaryFile() as filt:
            r.create_filter(filt.fileno())
            proc=subprocess.Popen(r.command(root,filt.fileno(),outer,canary),
                env=r.CLEAN,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                pass_fds=(filt.fileno(),),close_fds=True,preexec_fn=r.limits,
                start_new_session=True,bufsize=0)
            try:
                pre,digest=exchange(proc,p,r,secrets.token_hex(32))
            finally:
                cleanup(proc)
        require(staged==inventory(root) and r.source_inventory(pairs)==hashes
                and pinned()==sources and a.pinned_sources()==gp and g.pinned_sources()==prior
                and canary.read_bytes()==b"synthetic outside marker","source or evidence changed")
        print("".join(pre),end="")
        print("PASS bounded-pipe-exchange")
        print("PASS exact-session-sequence-request-binding")
        print("PASS exact-fixed-proposal-zero-updates")
        print("PASS clean-eof-and-exit")
        print("REQUEST SHA256",digest)
        print("RUNTIME-SOURCE INVENTORY SHA256",r.inventory_digest(hashes),"files",len(hashes))
        print("STAGED-ROOT INVENTORY SHA256",r.inventory_digest(staged),"files",len(staged))
        print("G02-F02 SYNTHETIC COMMUNICATION PROBE PASS; EXP-G03 NOT AUTHORIZED")

def main():
    if sys.argv[1:]!=["--verify-development-only"]:
        print("EXP-G03 NOT AUTHORIZED; use only --verify-development-only",file=sys.stderr)
        return 2
    try: verify()
    except Exception as exc:
        print("G02-F02 HOLD: "+str(exc),file=sys.stderr)
        return 2
    return 0

if __name__=="__main__":
    sys.exit(main())
