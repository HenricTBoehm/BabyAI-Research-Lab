"""One fixed prefix verification/proposal in the existing isolated learner."""
import hashlib,os,stat,sys,types
PINS={"/r01_probe.py":"c30daf5e425cdd060f1aaf0e0b91e6cf20ca2ba6edf465c659261791bdb1c7c6",
      "/learner.py":"f22a4218720857819b98ece9c23b0a37eeeebcede0d3fe9211cb5d31a5a2fe99",
      "/protocol.py":"0a17030f1c8477c989182554090a3e5bdb3eea4a6bf93a1691cbcf036ea18b0e"}
def load(path,name):
    with open(path,"rb") as f: raw=f.read()
    if hashlib.sha256(raw).hexdigest()!=PINS[path]: raise RuntimeError("source pin")
    m=types.ModuleType(name); m.__file__=path; sys.modules[name]=m
    exec(compile(raw,path,"exec"),m.__dict__); return m
def main():
    if os.getpid()!=1 or sys.executable!="/runtime/bin/python3.12" or len(sys.argv)!=9: return 2
    r=load("/r01_probe.py","_r01_kernel"); r.main()
    p=load("/protocol.py","_r01_protocol"); l=load("/learner.py","_r01_learner")
    for fd in (0,1): p.require(stat.S_ISFIFO(os.fstat(fd).st_mode),"pipe")
    p.require(not any(os.path.exists(x) for x in ("/fixture.py","/journal.sqlite3","/receipts","/home","/tmp","/controller.py","/usr/bin")),"private source visible")
    print("G02-F02 READY",flush=True)
    data=bytearray()
    while True:
        chunk=os.read(0,p.MAX_FRAME+2-len(data))
        if not chunk: break
        data.extend(chunk); p.require(len(data)<=p.MAX_FRAME+1,"overflow")
    req=p.parse(bytes(data)); m=p.manifest(req["token"]); s=l.initial(p.digest(m),p.digest(["F02-GENESIS",m]))
    for payload,head in p.records(req["token"],len(req["prefix"])):
        i=payload["intent"]
        s,_=l.handle(s,l.committed_frame(s,i["ordinal"],i["action"],i["before"],payload["after"],i["identity"],head))
    action=None
    if req["kind"]=="PROPOSE":
        before=p.SCRIPT[len(req["prefix"])][0]
        same,reply=l.handle(s,l.proposal_frame(s,before))
        p.require(same is s,"proposal mutated"); action=l.decode(reply)["action"]
    result=p.encode(p.response(req,s.fingerprint(),action))
    p.require(os.write(1,result)==len(result),"short response")
    return 0
if __name__=="__main__":
    try: sys.exit(main())
    except Exception:
        print("F05-R01 CHILD HOLD",file=sys.stderr); sys.exit(2)
