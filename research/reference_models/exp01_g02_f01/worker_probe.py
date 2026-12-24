"""Fixed G02-F01 child probe. No input protocol, journal, runner or environment."""
import hashlib
import os
import sys
import types

R01_PROBE_SHA = "c30daf5e425cdd060f1aaf0e0b91e6cf20ca2ba6edf465c659261791bdb1c7c6"
LEARNER_SHA = "f22a4218720857819b98ece9c23b0a37eeeebcede0d3fe9211cb5d31a5a2fe99"

def check(ok,label):
    if not ok:
        raise RuntimeError(label)
    print("PASS "+label,flush=True)

def load_fixed(path,expected,name):
    with open(path,"rb") as f:
        source=f.read()
    if hashlib.sha256(source).hexdigest()!=expected:
        raise RuntimeError("pinned child source mismatch")
    mod=types.ModuleType(name)
    mod.__file__=path
    sys.modules[name]=mod
    exec(compile(source,path,"exec"),mod.__dict__)
    return mod

def main():
    # The R01 probe runs in THIS process before the learner module is loaded.
    pid=os.getpid()
    if pid!=1 or sys.executable!="/runtime/bin/python3.12" or len(sys.argv)!=9:
        print("EXP-G03 NOT AUTHORIZED; fixed isolated development probe only",file=sys.stderr)
        raise SystemExit(2)
    keys=("user","mnt","pid","net","ipc","uts","cgroup")
    original=[os.readlink("/proc/self/ns/"+k) for k in keys]
    r=load_fixed("/r01_probe.py",R01_PROBE_SHA,"_g02_r01_probe")
    r.main()
    l=load_fixed("/learner.py",LEARNER_SHA,"_g02_f03_learner")
    check(os.getpid()==pid==1,"same-isolated-pid1")
    check(l.__file__=="/learner.py","pinned-learner-loaded")
    check(not any(os.path.exists(p) for p in ("/home","/journal.sqlite3","/receipts","/controller.py",
                                             "/fixture.py","/guard.py","/usr/bin","/runtime/lib/python3.12/ctypes",
                                             "/runtime/lib/python3.12/sqlite3","/runtime/lib/python3.12/subprocess.py")),
          "private-inputs-and-unneeded-runtime-absent")
    check(not any(n in sys.modules for n in ("sqlite3","ctypes","subprocess","socket","fixture","controller")),
          "learner-no-controller-imports")
    # Fixed artificial probe bindings; NOT F02 journal evidence and NOT a run/seed.
    manifest=l.digest(["G02-F01-SYNTHETIC-ARITHMETIC-PROBE"])
    genesis=l.digest(["G02-F01-SYNTHETIC-GENESIS",manifest])
    s=l.initial(manifest,genesis)
    unchanged, reply=l.handle(s,l.proposal_frame(s,"plain"))
    p=l.decode(reply)
    check(unchanged is s and s.steps==0 and p["action"]=="observe"
          and p["prediction"]==[[1,3],[1,3],[1,3]],"fixed-synthetic-proposal")
    # One predetermined mathematical test input, not a local persistence claim.
    i=l.digest(["F02-INTENT",manifest,1,genesis,"observe","plain"])
    payload={"intent":{"ordinal":1,"prior_head":genesis,"manifest":manifest,
                       "action":"observe","before":"plain","identity":i},"after":"marked"}
    h=l.digest(["F02-COMMIT",payload])
    updated,reply=l.handle(s,l.committed_frame(s,1,"observe","plain","marked",i,h))
    out=l.decode(reply)
    check(updated.steps==1 and s.steps==0 and out["prediction_before"]==[[1,3]]*3
          and out["prediction_after"]==[[1,4],[1,2],[1,4]]
          and out["brier_before"]==[2,3] and updated.cells[1:]==s.cells[1:],
          "fixed-synthetic-arithmetic")
    check(updated.fingerprint()==EXPECTED_MODEL and updated.head==EXPECTED_HEAD,
          "fixed-model-fingerprint")
    try:
        l.handle(updated,b'{"kind":"EXECUTE"}')
    except l.Hold:
        check(True,"invalid-message-denied")
    else:
        raise RuntimeError("invalid message accepted")
    check(os.getpid()==pid and sorted(int(x) for x in os.listdir("/proc") if x.isdigit())==[1],
          "no-extra-process-after-model")
    check([os.readlink("/proc/self/ns/"+k) for k in keys]==original,"post-model-namespaces-stable")
    with open("/proc/self/status",encoding="ascii") as f:
        status=dict(line.split(":",1) for line in f if ":" in line)
    check(all(int(status[k].strip(),16)==0 for k in ("CapInh","CapPrm","CapEff","CapBnd","CapAmb"))
          and status["NoNewPrivs"].strip()=="1" and status["Seccomp"].strip()=="2",
          "post-model-security-state")
    live=[]
    for name in os.listdir("/proc/self/fd"):
        try: os.readlink("/proc/self/fd/"+name)
        except FileNotFoundError: continue
        live.append(int(name))
    check(sorted(live)==[0,1,2],"post-model-no-extra-fds")
    check(os.read(0,1)==b"","stdin-eof-no-ipc")
    print("G02-F01 SYNTHETIC LEARNER PROBE COMPLETE",flush=True)

# Exact cross-check constants derived separately from declared arithmetic.
EXPECTED_MODEL="5b9bf43928070820b460c4a1553650a56fac77f0f0f0bc237c0db6fca24141c6"
EXPECTED_HEAD="dda2e98f12ec3ada99b495d581d48f82c08de58ece2dbe5b2a527191bfc229e5"

if __name__=="__main__":
    main()
