"""Narrow dependency-discovery correction for two G02-F01 CPython extensions."""
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import types

class Hold(RuntimeError):
    pass

def require(ok,reason):
    if not ok:
        raise Hold(reason)

def launch(*args,**kwargs):
    raise Hold("EXP-G03 NOT AUTHORIZED; no exploration or pilot launch")

BASE=Path(__file__).resolve().parent
G02=BASE.parent/"exp01_g02_f01"
PINS={
    G02/"isolate_learner.py":"bc3d44177c0e0853a82c095dc7402aefe76c50da74f19cae1671a3ac5c649122",
    G02/"worker_probe.py":"01d9ae7e06201f2f19291304c819a3cea298f95babf96110fec21676377ba05b",
}
STATIC_NAMES=frozenset(("_json.cpython-312-x86_64-linux-gnu.so",
                        "_opcode.cpython-312-x86_64-linux-gnu.so"))
MAX_ELF=16*1024*1024
# Conservative allowlist of dynamic tags used by ordinary dependency-free
# x86-64 ELF shared objects. Unknown tags (including loader redirections,
# NEEDED, RUNPATH, RPATH, AUDIT, FILTER, AUXILIARY, VERNEED) fail closed.
ALLOWED_TAGS=frozenset((2,3,4,5,6,7,8,9,10,11,12,13,16,17,18,19,20,23,24,
                        25,26,27,28,30,34,35,36,37,
                        0x6ffffef5,0x6ffffff0,0x6ffffff9,0x6ffffffa,
                        0x6ffffffb,0x6ffffffc,0x6ffffffd))

def pinned_sources():
    data={}
    for path,sha in PINS.items():
        raw=path.read_bytes()
        require(hashlib.sha256(raw).hexdigest()==sha,"G02-F01 source pin mismatch: "+path.name)
        data[path]=raw
    return data

def load_g02(data):
    mod=types.ModuleType("_g02_f01_r01_pinned")
    mod.__file__=str(G02/"isolate_learner.py")
    sys.modules[mod.__name__]=mod
    exec(compile(data[G02/"isolate_learner.py"],mod.__file__,"exec"),mod.__dict__)
    return mod

def verify_no_external_dynamic_dependencies(raw):
    """Narrow ELF64 little-endian x86-64 ET_DYN structural check.

    Not a general ELF validator; it specifically rejects external dependency
    and loader-redirection tags in the mapped PT_DYNAMIC table.
    """
    require(type(raw) is bytes and 64<=len(raw)<=MAX_ELF,"ELF size/type")
    ident,kind,machine,version,entry,phoff,shoff,flags,ehsize,phentsize,phnum,_,_,_=struct.unpack_from("<16sHHIQQQIHHHHHH",raw)
    require(ident[:7]==b"\x7fELF\x02\x01\x01" and kind==3 and machine==62
            and version==1 and ehsize==64 and phentsize==56 and 1<=phnum<=128
            and phoff>=64 and phoff+56*phnum<=len(raw),"unexpected ELF header")
    loads=[]; dynamic=[]
    for n in range(phnum):
        typ,pflags,off,va,pa,fs,ms,align=struct.unpack_from("<IIQQQQQQ",raw,phoff+56*n)
        if typ in (1,2):
            require(off<=len(raw) and fs<=len(raw)-off and ms>=fs,"ELF segment out of bounds")
        if typ==1: loads.append((off,va,fs))
        if typ==2: dynamic.append((off,va,fs))
        require(typ!=3,"ELF interpreter present")
    require(len(dynamic)==1 and loads,"missing or ambiguous PT_DYNAMIC")
    off,va,fs=dynamic[0]
    require(16<=fs<=65536 and fs%16==0,"invalid dynamic table size")
    require(any(lo<=off and off+fs<=lo+size and va==lv+off-lo
                for lo,lv,size in loads),"dynamic table not mapped by PT_LOAD")
    tags={}
    ended=False
    for pos in range(off,off+fs,16):
        tag,val=struct.unpack_from("<qQ",raw,pos)
        if ended:
            require(tag==0 and val==0,"data after DT_NULL")
        elif tag==0:
            require(val==0,"invalid DT_NULL")
            ended=True
        else:
            require(tag in ALLOWED_TAGS,"external or unsupported dynamic tag: "+hex(tag))
            require(tag not in tags,"duplicate dynamic tag")
            tags[tag]=val
    require(ended and all(t in tags for t in (5,6,10,11)) and tags[10]>0
            and tags[11]==24,"incomplete dynamic symbol/string metadata")
    def in_load(addr,size):
        return any(lv<=addr and addr+size<=lv+length for _,lv,length in loads)
    require(in_load(tags[5],tags[10]) and in_load(tags[6],24),"unmapped symbol/string table")
    return True

class StageRuntime:
    """Narrow staging adapter; original R01 kernel command remains untouched."""
    def __init__(self,r):
        self.r=r
        self.accepted=[]
    def __getattr__(self,name):
        return getattr(self.r,name)
    def dependencies(self,source,root):
        source=Path(source)
        if source.name not in STATIC_NAMES:
            return self.r.dependencies(source,root)
        # Exact two selected extension names. All other source paths still use
        # the historical strict resolver, without this exception.
        result=subprocess.run([self.r.LDD,str(source)],env=self.r.CLEAN,
                              capture_output=True,text=True,timeout=10)
        require(not result.stderr and result.returncode==0,"ldd failure or stderr: "+source.name)
        lines=result.stdout.splitlines()
        require(lines,"empty ldd result")
        if len(lines)==1 and lines[0].strip()=="statically linked":
            require(source.stat().st_size<=MAX_ELF,"ELF too large")
            raw=source.read_bytes()
            # Match the exact previously staged native extension bytes.
            staged=root/"runtime/lib/python3.12/lib-dynload"/source.name
            require(staged.is_file() and staged.read_bytes()==raw,"staged extension mismatch")
            verify_no_external_dynamic_dependencies(raw)
            self.accepted.append((source.name,hashlib.sha256(raw).hexdigest()))
            return
        require(not any("statically linked" in line for line in lines),"ambiguous static report")
        # No fallback: ordinary dynamic output is handled by the original resolver.
        return self.r.dependencies(source,root)

def verify():
    sources=pinned_sources()
    g=load_g02(sources)
    prior=g.pinned_sources()
    worker=sources[G02/"worker_probe.py"]
    r=g.load_r01(prior)
    r.requirements()
    outer=[os.readlink("/proc/self/ns/"+k) for k in r.NAMESPACES]
    adapter=StageRuntime(r)
    with tempfile.TemporaryDirectory(prefix="exp-g02-f01-r01-") as work:
        base=Path(work);root=base/"root";root.mkdir()
        canary=base/"outside-canary"
        canary.write_bytes(b"synthetic outside marker")
        pairs=g.runtime_sources(r,r.pinned_prefix())
        source_hashes=g.stage(adapter,root,pairs,prior,worker)
        inventory={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in root.rglob("*") if p.is_file()}
        for name,sha in adapter.accepted:
            print("ELF NO-NEEDED VERIFIED",name,sha)
        print("STATIC-EXTENSION VERIFIED COUNT",len(adapter.accepted))
        with tempfile.TemporaryFile() as filt,tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
            r.create_filter(filt.fileno())
            proc=subprocess.run(r.command(root,filt.fileno(),outer,canary),
                                env=r.CLEAN,stdin=subprocess.DEVNULL,stdout=out,stderr=err,
                                pass_fds=(filt.fileno(),),close_fds=True,preexec_fn=r.limits,timeout=20)
            out.seek(0);err.seek(0)
            stdout=out.read(r.LIMIT+1).decode("utf-8","replace")
            stderr=err.read(r.LIMIT+1).decode("utf-8","replace")
            print(stdout,end="")
            if stderr: print(stderr,file=sys.stderr,end="")
            g.validate(r,proc.returncode,stdout,stderr)
        after={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
               for p in root.rglob("*") if p.is_file()}
        require(inventory==after and r.source_inventory(pairs)==source_hashes
                and pinned_sources()==sources and g.pinned_sources()==prior
                and canary.read_bytes()==b"synthetic outside marker","source or evidence changed")
        print("G02-F01-R01 CONTROLLER CPython 3.13.5; LEARNER CPython 3.12.16")
        print("RUNTIME-SOURCE INVENTORY SHA256",r.inventory_digest(source_hashes),"files",len(source_hashes))
        print("STAGED-ROOT INVENTORY SHA256",r.inventory_digest(inventory),"files",len(inventory))
        print("G02-F01-R01 DEVELOPMENT ISOLATION PROBE PASS; EXP-G03 NOT AUTHORIZED")

def main():
    if sys.argv[1:]!=["--verify-development-only"]:
        print("EXP-G03 NOT AUTHORIZED; use only --verify-development-only",file=sys.stderr)
        return 2
    try:
        verify()
    except Exception as exc:
        print("G02-F01-R01 HOLD: "+str(exc),file=sys.stderr)
        return 2
    return 0

if __name__=="__main__":
    sys.exit(main())
