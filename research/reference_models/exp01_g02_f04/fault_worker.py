"""F04-A fixed fault probe; only synthetic journal content."""
import hashlib
import os
import stat
import sys
import types
import time
PINS={
    "/r01_probe.py":"c30daf5e425cdd060f1aaf0e0b91e6cf20ca2ba6edf465c659261791bdb1c7c6",
    "/learner.py":"f22a4218720857819b98ece9c23b0a37eeeebcede0d3fe9211cb5d31a5a2fe99",
    "/protocol.py":"b28461e347342a069aaaecfb9a3661f93b3799bef10141a19ef9cce7f7abb1ba",
}
def load(path,name):
    with open(path,"rb") as f: raw=f.read()
    if hashlib.sha256(raw).hexdigest()!=PINS[path]: raise RuntimeError("child source mismatch")
    mod=types.ModuleType(name); mod.__file__=path; sys.modules[name]=mod
    exec(compile(raw,path,"exec"),mod.__dict__)
    return mod

def main():
    if os.getpid()!=1 or sys.executable!="/runtime/bin/python3.12" or len(sys.argv)!=9:
        return 2
    keys=("user","mnt","pid","net","ipc","uts","cgroup")
    original=[os.readlink("/proc/self/ns/"+k) for k in keys]
    r=load("/r01_probe.py","_f03_kernel"); r.main()
    p=load("/protocol.py","_f03_protocol"); l=load("/learner.py","_f03_learner")
    for fd in (0,1):
        p.require(stat.S_ISFIFO(os.fstat(fd).st_mode),"pipe endpoint required")
    p.require(not any(os.path.exists(x) for x in ("/home","/tmp","/controller.py","/journal.sqlite3","/receipts","/usr/bin","/runtime/lib/python3.12/sqlite3")),"private inputs visible")
    with open("/fault-mode","r",encoding="ascii") as f: mode=f.read(40)
    p.require(mode in ("before-ready","after-ready","after-result","wrong-result","nonzero"),"invalid fixture")
    if mode=="before-ready":
        # No request should be sent. Block on the existing pipe until killed.
        os.read(0,1)
        raise RuntimeError("unexpected before-ready EOF/input")
    # Reuse the exact pinned F02 transport readiness marker, not a release token.
    print("G02-F02 READY",flush=True)
    data=bytearray()
    while True:
        chunk=os.read(0,p.MAX_FRAME+2-len(data))
        if not chunk: break
        data.extend(chunk)
        p.require(len(data)<=p.MAX_FRAME+1,"request overflow")
    req=p.parse_request(bytes(data))
    if mode=="after-ready":
        # nanosleep is intentionally not permitted. Bounded busy wait, subject
        # to the existing CPU cap and the shorter controller deadline.
        until=time.monotonic()+5
        while time.monotonic()<until: pass
        raise RuntimeError("fault fixture deadline")
    i=req["payload"]["intent"]
    s=l.initial(i["manifest"],i["prior_head"])
    p.require(s.fingerprint()==p.model_hash(req,False) and s.steps==0,"initial model mismatch")
    unchanged,proposal=l.handle(s,l.proposal_frame(s,"plain"))
    p.require(unchanged is s and l.decode(proposal)["action"]=="observe","fixed proposal mismatch")
    updated,reply=l.handle(s,l.committed_frame(s,1,"observe","plain","marked",i["identity"],req["head"]))
    p.require(s.steps==0 and s.fingerprint()==p.model_hash(req,False)
              and updated.steps==1 and updated.head==req["head"]
              and updated.fingerprint()==p.model_hash(req,True),"model update mismatch")
    p.require(os.getpid()==1 and [os.readlink("/proc/self/ns/"+k) for k in keys]==original,"namespace changed")
    with open("/proc/self/status",encoding="ascii") as f:
        status=dict(line.split(":",1) for line in f if ":" in line)
    p.require(all(int(status[k].strip(),16)==0 for k in ("CapInh","CapPrm","CapEff","CapBnd","CapAmb"))
              and status["NoNewPrivs"].strip()=="1" and status["Seccomp"].strip()=="2","security state changed")
    live=[]
    for name in os.listdir("/proc/self/fd"):
        try: os.readlink("/proc/self/fd/"+name)
        except FileNotFoundError: continue
        live.append(int(name))
    p.require(sorted(live)==[0,1,2],"extra descriptors")
    out=p.response(req,l.decode(reply))
    if mode=="wrong-result": out["steps"]=0
    result=p.encode(out)
    p.require(os.write(1,result)==len(result),"short response write")
    if mode in ("after-result","wrong-result"):
        until=time.monotonic()+5
        while time.monotonic()<until: pass
        raise RuntimeError("fault fixture deadline")
    if mode=="nonzero": return 7
    return 0
if __name__=="__main__":
    try: sys.exit(main())
    except Exception:
        print("G02-F03 CHILD HOLD",file=sys.stderr)
        sys.exit(2)
