"""Only the fixed synthetic pipe exchange; no learning update or world interaction."""
import hashlib
import os
import sys
import types

PINS = {
    "/r01_probe.py": "c30daf5e425cdd060f1aaf0e0b91e6cf20ca2ba6edf465c659261791bdb1c7c6",
    "/learner.py": "f22a4218720857819b98ece9c23b0a37eeeebcede0d3fe9211cb5d31a5a2fe99",
}

def load_fixed(path, expected, name):
    with open(path, "rb") as f:
        raw = f.read()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise RuntimeError("child source mismatch")
    mod = types.ModuleType(name)
    mod.__file__ = path
    sys.modules[name] = mod
    exec(compile(raw, path, "exec"), mod.__dict__)
    return mod

def main():
    if os.getpid() != 1 or sys.executable != "/runtime/bin/python3.12" or len(sys.argv) != 9:
        return 2
    keys = ("user","mnt","pid","net","ipc","uts","cgroup")
    original = [os.readlink("/proc/self/ns/"+k) for k in keys]
    r = load_fixed("/r01_probe.py", PINS["/r01_probe.py"], "_f02_r01")
    r.main()
    p = load_fixed("/protocol.py", PROTOCOL_SHA, "_f02_protocol")
    l = load_fixed("/learner.py", PINS["/learner.py"], "_f02_learner")
    for fd in (0,1):
        if not __import__("stat").S_ISFIFO(os.fstat(fd).st_mode):
            raise RuntimeError("pipe endpoint required")
    if any(os.path.exists(path) for path in ("/home","/controller.py","/journal.sqlite3","/receipts","/usr/bin")):
        raise RuntimeError("private inputs visible")
    print("G02-F02 READY", flush=True)
    data = bytearray()
    while True:
        chunk = os.read(0, p.MAX_FRAME+2-len(data))
        if not chunk:
            break
        data.extend(chunk)
        p.require(len(data)<=p.MAX_FRAME+1, "request overflow")
    req = p.parse_request(bytes(data))
    s = l.initial(p.MANIFEST,p.GENESIS)
    before = s.fingerprint()
    same, reply = l.handle(s,l.proposal_frame(s,"plain"))
    p.require(same is s and s.steps==0 and s.fingerprint()==before==p.MODEL, "model mutated")
    p.require(os.getpid()==1 and [os.readlink("/proc/self/ns/"+k) for k in keys]==original,
              "namespace changed")
    with open("/proc/self/status",encoding="ascii") as f:
        status = dict(line.split(":",1) for line in f if ":" in line)
    p.require(all(int(status[k].strip(),16)==0 for k in ("CapInh","CapPrm","CapEff","CapBnd","CapAmb"))
              and status["NoNewPrivs"].strip()=="1" and status["Seccomp"].strip()=="2",
              "security state changed")
    live=[]
    for name in os.listdir("/proc/self/fd"):
        try: os.readlink("/proc/self/fd/"+name)
        except FileNotFoundError: continue
        live.append(int(name))
    p.require(sorted(live)==[0,1,2], "extra descriptors")
    result = p.encode(p.response(req,l.decode(reply)))
    p.require(os.write(1,result)==len(result), "short response write")
    return 0

PROTOCOL_SHA = "96376fa46a8f12401b56f6bd0a89ee5c0fb841bdd650e6b86421738eb12f82b2"
if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        print("G02-F02 CHILD HOLD",file=sys.stderr)
        sys.exit(2)
