"""G02-F01: fixed synthetic Learner process; no live IPC, environment, journal or runner."""
import hashlib
import os
from pathlib import Path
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
R01=BASE.parent/"exp01_g01_f01_r01"
F03=BASE.parent/"exp01_g01_f03"
PINNED={
    R01/"isolate.py":"bcbb868f12831bb1e093f4ae724c1df1242d1a44966e77bef24701712856e1b6",
    R01/"probe.py":"c30daf5e425cdd060f1aaf0e0b91e6cf20ca2ba6edf465c659261791bdb1c7c6",
    F03/"learner.py":"f22a4218720857819b98ece9c23b0a37eeeebcede0d3fe9211cb5d31a5a2fe99",
}
# Explicit additive source list (no whole stdlib, no auto dependency search).
# Frozen modules are present as source landmarks/fallbacks in the declared runtime.
EXTRA_PY=tuple("""
_collections_abc.py _weakrefset.py abc.py ast.py codecs.py contextlib.py copy.py
copyreg.py dataclasses.py decimal.py dis.py enum.py fractions.py functools.py
genericpath.py hashlib.py inspect.py io.py keyword.py linecache.py numbers.py
opcode.py operator.py posixpath.py reprlib.py stat.py token.py tokenize.py
types.py warnings.py weakref.py zipimport.py
collections/__init__.py collections/abc.py
importlib/__init__.py importlib/_bootstrap.py importlib/_bootstrap_external.py
importlib/machinery.py json/__init__.py json/decoder.py json/encoder.py json/scanner.py
re/__init__.py re/_casefix.py re/_compiler.py re/_constants.py re/_parser.py
""".split())
EXTRA_EXT=("_blake2","_decimal","_hashlib","_json","_opcode","math")
MARKERS={
    "same-isolated-pid1","pinned-learner-loaded",
    "private-inputs-and-unneeded-runtime-absent","learner-no-controller-imports",
    "fixed-synthetic-proposal","fixed-synthetic-arithmetic","fixed-model-fingerprint",
    "invalid-message-denied","no-extra-process-after-model",
    "post-model-namespaces-stable","post-model-security-state","post-model-no-extra-fds",
    "stdin-eof-no-ipc",
}

def pinned_sources():
    data={}
    for path,sha in PINNED.items():
        b=path.read_bytes()
        require(hashlib.sha256(b).hexdigest()==sha,"prior source pin mismatch: "+path.name)
        data[path]=b
    return data

def load_r01(data):
    # Compile ONLY the exact pinned local R01 bytes. No external module search.
    module=types.ModuleType("_g02_f01_pinned_r01")
    module.__file__=str(R01/"isolate.py")
    sys.modules[module.__name__]=module
    exec(compile(data[R01/"isolate.py"],module.__file__,"exec"),module.__dict__)
    return module

def runtime_sources(r,prefix):
    prefix=prefix.resolve(strict=True)
    lib=prefix/"lib/python3.12"
    pairs=r.runtime_sources(prefix)
    for name in EXTRA_PY:
        pairs.append((lib/name,Path("runtime/lib/python3.12")/name))
    for name in EXTRA_EXT:
        filename=name+".cpython-312-x86_64-linux-gnu.so"
        pairs.append((lib/"lib-dynload"/filename,Path("runtime/lib/python3.12/lib-dynload")/filename))
    result=[]
    dests=set()
    for source,dest in pairs:
        source=source.resolve(strict=True)
        require(source.is_relative_to(prefix) and source.is_file(),"escaped or missing runtime source")
        require(dest not in dests,"duplicate staged destination")
        dests.add(dest)
        result.append((source,dest))
    return result

def write_source(path,data):
    with open(path,"xb") as f:
        f.write(data)
    path.chmod(0o444)

def stage(r,root,pairs,data,worker):
    expected=r.source_inventory(pairs)
    for source,dest in pairs:
        r.copy_file(source,root/dest)
        require(hashlib.sha256((root/dest).read_bytes()).hexdigest()==expected[str(dest)],
                "staged source differs")
        if dest==Path("runtime/bin/python3.12") or dest.suffix==".so":
            r.dependencies(source,root)
    write_source(root/"r01_probe.py",data[R01/"probe.py"])
    write_source(root/"learner.py",data[F03/"learner.py"])
    write_source(root/"probe.py",worker)
    (root/"proc").mkdir()
    (root/"scratch").mkdir()
    root.chmod(0o755)
    for p in root.rglob("*"):
        if p.is_dir():
            p.chmod(0o755)
    require(r.source_inventory(pairs)==expected,"runtime modified during staging")
    return expected

def validate(r,code,stdout,stderr):
    require(code==0 and not stderr,"probe failure or unexpected stderr")
    lines=stdout.splitlines()
    require(lines.count("F01 SYNTHETIC PROBE COMPLETE")==1,"missing/duplicate R01 terminal evidence")
    split=lines.index("F01 SYNTHETIC PROBE COMPLETE")
    r.validate_report(0,"\n".join(lines[:split+1]))
    new=lines[split+1:]
    require(len(new)==len(MARKERS)+1 and new[-1]=="G02-F01 SYNTHETIC LEARNER PROBE COMPLETE"
            and set(new[:-1])=={"PASS "+m for m in MARKERS},"missing/ambiguous learner evidence")

def verify():
    data=pinned_sources()
    worker=(BASE/"worker_probe.py").read_bytes()
    r=load_r01(data)
    # Strict original requirements: exact system 3.13.5, -I -S -B,
    # non-root, tool ownership/modes, fixed passwd-home runtime.
    r.requirements()
    outer=[os.readlink("/proc/self/ns/"+k) for k in r.NAMESPACES]
    with tempfile.TemporaryDirectory(prefix="exp-g02-f01-") as work:
        base=Path(work)
        root=base/"root"
        root.mkdir()
        canary=base/"outside-canary"
        canary.write_bytes(b"synthetic outside marker")
        pairs=runtime_sources(r,r.pinned_prefix())
        source_hashes=stage(r,root,pairs,data,worker)
        inventory={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in root.rglob("*") if p.is_file()}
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
            validate(r,proc.returncode,stdout,stderr)
        after={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
               for p in root.rglob("*") if p.is_file()}
        require(inventory==after and r.source_inventory(pairs)==source_hashes
                and pinned_sources()==data and (BASE/"worker_probe.py").read_bytes()==worker
                and canary.read_bytes()==b"synthetic outside marker","source or evidence changed")
        print("G02-F01 CONTROLLER CPython 3.13.5; LEARNER CPython 3.12.16")
        print("RUNTIME-SOURCE INVENTORY SHA256",r.inventory_digest(source_hashes),"files",len(source_hashes))
        print("STAGED-ROOT INVENTORY SHA256",r.inventory_digest(inventory),"files",len(inventory))
        print("G02-F01 DEVELOPMENT ISOLATION PROBE PASS; EXP-G03 NOT AUTHORIZED")

def main():
    if sys.argv[1:]!=["--verify-development-only"]:
        print("EXP-G03 NOT AUTHORIZED; use only --verify-development-only",file=sys.stderr)
        return 2
    try:
        verify()
    except Exception as exc:
        # Includes pinned R01 Hold; do not retry or fall back.
        print("G02-F01 HOLD: "+str(exc),file=sys.stderr)
        return 2
    return 0

if __name__=="__main__":
    sys.exit(main())
