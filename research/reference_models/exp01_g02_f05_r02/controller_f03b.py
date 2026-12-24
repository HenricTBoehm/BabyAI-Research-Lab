"""F03-B variant of the fixed R04 controller; no exploration entrypoint."""
import ctypes
import errno
import hashlib
import os
from pathlib import Path
import pwd
import resource
import secrets
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import time
import types

BASE = Path(__file__).resolve().parent
PRIOR = BASE.parent/"exp01_g02_f05_r01/controller.py"
PINS = {
    PRIOR: "a4441c268b23603373e3bc96719709034e8979dd25eae16f9fad5ae9f152774b",
    BASE/"protocol.py": "a4838e37fa34570ada84dbcd540f790fcf9c5c8ebd4cdcb48f6dde18e36120df",
    BASE/"adapter_f03b.py": "990a5f02a12b2cc27d6e1d0ea19dc88c9c1df0c0fdef15007581d825d822c641",
    BASE/"durability.py": "ad9dfddada7008bfffb03330aaccd4b16d83f849b1b8fbe35b35cb7a6e717538",
    BASE/"worker.py": "9fc950e1f5b70a5ba43add4e242a04e47bfd5de6f49effe7a4cb8f01d1ebf4bc",
}
WALL = 120
FAULT_WALL = 4
RAM = 512*1024*1024
CPU = 60
SCRATCH = 16*1024*1024
FILE = 64*1024
DENY = ("socket", "connect", "bind", "listen", "accept", "accept4", "io_uring_setup")
READY = "PASS outer-boundaries-ready"
COMPLETE = "PASS closed-journal-eight-exact-checkpoints-fresh-replay"
STAGING_PARENT = "/tmp/opencode"
# A separately qualified and owner-bound profile must supply the fields of
# durability.Storage. This development revision has no target storage binding.
QUALIFIED_STORAGE = None
INPUT = Path("/input")
EVIDENCE = Path("/evidence")


class Hold(RuntimeError):
    pass


def require(condition, reason):
    if not condition:
        raise Hold(reason)


def launch(*args, **kwargs):
    raise Hold("EXP-G03 NOT AUTHORIZED")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pinned():
    data = {path: path.read_bytes() for path in PINS}
    for path, digest in PINS.items():
        require(sha(data[path]) == digest, "R02 source pin: " + path.name)
    return data


def load(path, source, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(source[path], str(path), "exec"), module.__dict__)
    return module


class Harness:
    def __init__(self):
        self.src = pinned()
        self.p = load(BASE/"protocol.py", self.src, "_r02_protocol")
        self.a = load(BASE/"adapter_f03b.py", self.src, "_r02_f03b_adapter")
        self.d = load(BASE/"durability.py", self.src, "_r02_f03b_durability")
        self.storage = None if QUALIFIED_STORAGE is None else self.d.Storage(**QUALIFIED_STORAGE)
        self.old = load(PRIOR, self.src, "_r02_r01")
        self.previous = self.old.Harness()
        h = self.previous.h
        self.r, self.j, self.f = h.r, h.j, h.f
        self.fixture = self.previous.fixture
        self.size, self.write_new = self.old.size, self.old.write_new
        self.sources = {}
        for data in (self.src, self.previous.src, h.src, h.cs, h.fp, h.gp, h.prior):
            for path, raw in data.items():
                require(path not in self.sources or self.sources[path] == raw, "conflicting source pins")
                self.sources[path] = raw
        self.sources[Path(__file__).resolve()] = Path(__file__).read_bytes()

    def check_sources(self):
        require(all(path.read_bytes() == raw for path, raw in self.sources.items()), "sources changed")

    def stage(self, root):
        h = self.previous.h
        checkout = root/"sources"
        for path, raw in self.sources.items():
            dest = checkout/path.relative_to(BASE.parent)
            dest.parent.mkdir(parents=True, exist_ok=True)
            h.g.write_source(dest, raw)
        learner = root/"learner"
        learner.mkdir()
        pairs = h.g.runtime_sources(self.r, self.r.pinned_prefix())
        runtime = h.g.stage(h.a.StageRuntime(self.r), learner, pairs, h.prior,
                            self.src[BASE/"worker.py"])
        h.g.write_source(learner/"protocol.py", self.src[BASE/"protocol.py"])
        h.g.write_source(root/"canary", b"outer-private synthetic marker")
        return pairs, runtime


class Exchange:
    def __init__(self, p, req, expected):
        self.p, self.req, self.expected = p, req, expected
        self.MAX_FRAME, self.encode, self.digest = p.MAX_FRAME, p.encode, p.digest
        self.accepted = False

    def request(self, token):
        require(self.req["token"] == token, "foreign pipe request")
        return self.req

    def verify_response(self, raw, req):
        require(not self.accepted and req == self.req and raw == self.p.encode(self.expected),
                "stale or invalid response")
        self.accepted = True


def inner(h, req, expected, deadline, staged):
    r, f = h.r, h.f
    root = INPUT/"learner"
    gate = Exchange(h.p, req, expected)
    obs = h.previous.old.ObservedTree()
    try:
        with tempfile.TemporaryFile(dir="/scratch") as filt:
            r.create_filter(filt.fileno())
            proc = subprocess.Popen(r.command(root, filt.fileno(), namespaces(r), INPUT/"canary"),
                                    env=r.CLEAN, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, pass_fds=(filt.fileno(),),
                                    preexec_fn=r.limits, start_new_session=True, bufsize=0)
            try:
                obs.capture(proc)
                timeout = min(20, deadline-time.monotonic())
                require(timeout > 0, "inner deadline")
                f.exchange(proc, gate, r, req["token"], timeout=timeout)
            finally:
                f.cleanup(proc)
            obs.verify_exit()
        require(gate.accepted and f.inventory(root) == staged, "inner exchange or staging evidence")
        print("PASS isolated-exchange", req["kind"], req["seq"], len(obs.fds), flush=True)
        return len(obs.fds)
    finally:
        obs.close()


def namespaces(r, pid="self"):
    return [os.readlink(f"/proc/{pid}/ns/{name}") for name in r.NAMESPACES]


def status(pid):
    return dict(line.split(":", 1) for line in Path(f"/proc/{pid}/status").read_text().splitlines()
                if ":" in line)


def outer_checks(h, original, host_canary):
    require(os.getpid() == 1 and os.getuid() == os.geteuid() == 65534
            and os.getgid() == os.getegid() == 65534, "outer PID/UID/GID")
    require(all(a != b for a, b in zip(namespaces(h.r), original)), "outer namespaces")
    st = status("self")
    require(all(int(st[key], 16) == 0 for key in ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb"))
            and st["NoNewPrivs"].strip() == "1" and st["Seccomp"].strip() == "2",
            "outer privilege boundary")
    require(dict(os.environ) == {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "PWD": "/scratch"},
            "outer environment")
    mounts = {}
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        fields = line.split()
        mounts[fields[4]] = fields[5].split(","), fields[fields.index("-")+1]
    require(all("ro" in mounts[path][0] for path in ("/", "/usr", "/input")),
            "outer read-only mounts")
    # The inner Bubblewrap bootstrap needs a directory on the outer root.
    bootstrap = Path("/tmp")
    mode = bootstrap.lstat().st_mode
    require("/tmp" not in mounts and stat.S_ISDIR(mode) and stat.S_IMODE(mode) == 0o555
            and not any(bootstrap.iterdir()), "outer /tmp bootstrap directory")
    require(mounts["/proc"][1] == "proc" and "rw" in mounts["/proc"][0]
            and "rw" in mounts["/evidence"][0] and mounts["/scratch"][1] == "tmpfs"
            and os.statvfs("/scratch").f_blocks * os.statvfs("/scratch").f_frsize <= SCRATCH,
            "outer proc, evidence or scratch mount")
    fds = sorted(int(p.name) for p in Path("/proc/self/fd").iterdir() if p.is_symlink())
    require(fds == [0, 1, 2] and
            [p.name for p in Path("/proc").iterdir() if p.name.isdigit()] == ["1"],
            "outer process or descriptor view")
    require(not Path(host_canary).exists() and not Path("/home").exists(), "host path visible")
    require(all(resource.getrlimit(kind) == (bound, bound) for kind, bound in
                ((resource.RLIMIT_AS, RAM), (resource.RLIMIT_CPU, CPU),
                 (resource.RLIMIT_FSIZE, FILE), (resource.RLIMIT_CORE, 0))), "outer limits")
    for family in (socket.AF_INET, socket.AF_UNIX):
        try:
            with socket.socket(family, socket.SOCK_STREAM):
                raise Hold("outer socket creation unexpectedly succeeded")
        except OSError as exc:
            require(exc.errno == errno.EPERM, "unexpected socket denial")
    h.j.private_dir(EVIDENCE)
    require(not any(EVIDENCE.iterdir()), "evidence root not fresh")


def child(mode, deadline, canary, original):
    require(Path(__file__).resolve() == INPUT/"sources"/BASE.name/"controller_f03b.py"
            and len(original) == 7 and time.monotonic() < deadline, "outer entry binding")
    h = Harness()
    outer_checks(h, original, canary)
    mount = h.d.outer_mount(EVIDENCE, h.storage)
    if mode == "fault":
        if os.fork() == 0:
            while True:
                signal.pause()
    print(READY, flush=True)
    require(sys.stdin.buffer.read(4) == b"GO\n" and time.monotonic() < deadline,
            "missing host authorization")
    if mode == "fault":
        while True:
            signal.pause()
    raw = (INPUT/"manifest.json").read_bytes()
    m = h.p.decode(raw)
    require(m.get("scope") == h.p.SCOPE and m.get("seed") is None, "manifest scope")
    token = m["identity"]
    h.write_new(h.j, EVIDENCE/"session-manifest.json", raw)

    def persist(ordinal):
        h.d.sync_commit(EVIDENCE, h.storage, mount, h.j, ordinal)

    session = h.a.Session(h, h.p, EVIDENCE, token, sha(raw), deadline, persist=persist)
    staged = h.f.inventory(INPUT/"learner")
    observed = 0

    def run(req, expected):
        nonlocal observed
        observed += inner(h, req, expected, deadline, staged)

    with h.j.SyntheticJournal.create(session.jroot, session.name) as writer:
        for _ in h.a.SCRIPT:
            session.step(writer, run)
    require(session.attempts == len(session.prefix) == len(session.anchors) == 8,
            "session incomplete")
    session.exchange(run, "FINAL-REPLAY")
    model = session.audit()
    h.check_sources()
    print(COMPLETE, flush=True)
    print("OBSERVED INNER EXITS", observed, flush=True)
    print("JOURNAL HEAD SHA256", model["head"], flush=True)
    print("FINAL CHECKPOINT SHA256", sha(session.anchors[-1]), flush=True)


def limits():
    for kind, bound in ((resource.RLIMIT_AS, RAM), (resource.RLIMIT_CPU, CPU),
                        (resource.RLIMIT_FSIZE, FILE), (resource.RLIMIT_CORE, 0)):
        resource.setrlimit(kind, (bound, bound))


def outer_filter(r, fd):
    lib = ctypes.CDLL(r.LIBSECCOMP)
    lib.seccomp_init.argtypes = [ctypes.c_uint32]
    lib.seccomp_init.restype = ctypes.c_void_p
    lib.seccomp_rule_add.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint]
    lib.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    lib.seccomp_export_bpf.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.seccomp_release.argtypes = [ctypes.c_void_p]
    ctx = lib.seccomp_init(0x7fff0000)
    require(ctx, "cannot initialize outer seccomp")
    try:
        for name in DENY:
            nr = lib.seccomp_syscall_resolve_name(name.encode("ascii"))
            require(nr >= 0 and lib.seccomp_rule_add(ctx, 0x00050000 | errno.EPERM, nr, 0) == 0,
                    "outer seccomp rule " + name)
        require(lib.seccomp_export_bpf(ctx, fd) == 0, "outer seccomp export")
        os.lseek(fd, 0, os.SEEK_SET)
    finally:
        lib.seccomp_release(ctx)


def outer_command(h, stage, evidence, canary, filt, mode, deadline):
    r = h.r
    entry = str(INPUT/"sources"/BASE.name/"controller_f03b.py")
    args = [r.UNSHARE, "--user", "--map-root-user", "--net", "--", r.BWRAP,
            "--unshare-user", "--unshare-pid", "--unshare-ipc", "--unshare-uts",
            "--unshare-cgroup", "--uid", "65534", "--gid", "65534", "--cap-drop", "ALL",
            "--as-pid-1", "--new-session", "--die-with-parent", "--clearenv",
            "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "LC_ALL", "C",
            "--tmpfs", "/", "--ro-bind", "/usr", "/usr",
            "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib",
            "--symlink", "usr/lib64", "/lib64", "--proc", "/proc", "--dev", "/dev",
            "--ro-bind", str(stage), str(INPUT), "--bind", str(evidence), str(EVIDENCE),
            "--size", str(SCRATCH), "--tmpfs", "/scratch", "--chmod", "1777", "/scratch",
            "--perms", "0555", "--dir", "/tmp",
            "--remount-ro", "/", "--chdir", "/scratch", "--seccomp", str(filt), "--",
            str(r.CONTROLLER), "-I", "-S", "-B", "-W", "error::ResourceWarning", entry,
            "--isolated-child", mode, str(deadline), str(canary), *namespaces(r)]
    return args, args[args.index(str(r.CONTROLLER)):]


def observe(h, launcher, command, mode, deadline):
    old = h.previous.old
    while time.monotonic() < deadline:
        require(launcher.poll() is None, "outer launcher exited before handshake")
        for pid in old.tree(launcher.pid):
            fd = None
            children = []
            transfer = False
            try:
                fd = os.pidfd_open(pid)
                path = Path(f"/proc/{pid}/cmdline")
                if path.read_bytes().split(b"\0")[:-1] != [os.fsencode(arg) for arg in command]:
                    continue
                if status(pid)["NSpid"].split()[-1] != "1" or old.exited(fd):
                    continue
                # The idle fault descendant is observed before releasing the handshake.
                if mode == "fault":
                    for descendant in old.tree(pid)-{pid}:
                        children.append(os.pidfd_open(descendant))
                    if len(children) != 1 or any(old.exited(x) for x in children):
                        continue
                transfer = True
                return fd, children
            except (FileNotFoundError, ProcessLookupError, PermissionError):
                continue
            finally:
                if not transfer:
                    for item in ([fd] if fd is not None else []) + children:
                        os.close(item)
        time.sleep(.01)
    raise Hold("outer PID namespace init or fault descendant not observed")


def kill(fd, old):
    if fd is not None and not old.exited(fd):
        try:
            signal.pidfd_send_signal(fd, signal.SIGKILL)
        except ProcessLookupError:
            pass


def check_budget(h, root, deadline, reserve=0):
    require(time.monotonic() < deadline, "external deadline")
    require(h.size(root) + reserve <= h.p.OUTPUT, "external evidence cap")


def supervise(h, root, stage, canary, mode):
    old = h.previous.old
    evidence = root/"data"
    evidence.mkdir(mode=0o700)
    h.d.host_data(root, h.storage)
    out, err = root/"stdout.log", root/"stderr.log"
    init = launcher_fd = None
    descendants = []

    def private_log(path):
        return open(path, "xb", opener=lambda name, flags: os.open(name, flags, 0o600))

    with (tempfile.TemporaryFile(dir=STAGING_PARENT) as filt, private_log(out) as stdout,
          private_log(err) as stderr):
        outer_filter(h.r, filt.fileno())
        deadline = time.monotonic() + (FAULT_WALL if mode == "fault" else WALL)
        args, command = outer_command(h, stage, evidence, canary, filt.fileno(), mode, deadline)
        proc = subprocess.Popen(args, env=h.r.CLEAN, stdin=subprocess.PIPE, stdout=stdout,
                                stderr=stderr, pass_fds=(filt.fileno(),), preexec_fn=limits,
                                start_new_session=True)
        try:
            launcher_fd = os.pidfd_open(proc.pid)
            while time.monotonic() < deadline:
                check_budget(h, root.parent, deadline, 2*1024*1024)
                if out.read_bytes().startswith((READY+"\n").encode()):
                    break
                require(proc.poll() is None, "outer failed before readiness; inspect retained stderr")
                time.sleep(.01)
            else:
                raise Hold("outer readiness deadline")
            init, descendants = observe(h, proc, command, mode, deadline)
            require(time.monotonic() < deadline and proc.stdin.write(b"GO\n") == 3, "host handshake")
            proc.stdin.close()
            while time.monotonic() < deadline:
                require(h.size(root.parent) <= h.p.OUTPUT, "external evidence cap")
                if proc.poll() is not None:
                    require(mode == "session" and proc.returncode == 0 and old.exited(init),
                            "outer nonzero, premature timeout-fault exit, or live init")
                    check_budget(h, root.parent, deadline)
                    return
                time.sleep(.02)
            kill(init, old)
            proc.wait(timeout=3)
            if mode != "fault":
                raise Hold("outer deadline exceeded")
            until = time.monotonic()+3
            while not all(old.exited(fd) for fd in [init, *descendants]) and time.monotonic() < until:
                time.sleep(.01)
            require(all(old.exited(fd) for fd in [init, *descendants])
                    and not any(evidence.iterdir()) and out.read_text() == READY+"\n"
                    and not err.read_bytes(), "invalid fault termination evidence")
            h.write_new(h.j, root/"watchdog.json", h.p.encode(
                {"scope": h.p.SCOPE, "fault_seconds": FAULT_WALL, "observed_exits": 2}))
            print("PASS external timeout fault; two observed namespace process exits", flush=True)
        finally:
            if proc.poll() is None:
                kill(init, old)
                if init is None:
                    kill(launcher_fd, old)
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    kill(launcher_fd, old)
                    proc.wait(timeout=3)
            proc.stdin.close()
            for fd in [launcher_fd, init, *descendants]:
                if fd is not None:
                    os.close(fd)


def post_audit(h, root, manifest, binding):
    data = root/"data"
    h.j.private_dir(data)
    names = {"journal", "session-manifest.json"}
    token = manifest["identity"]
    session = h.a.Session(h, h.p, data, token, binding, time.monotonic()+WALL)
    session.prefix = list(h.a.SCRIPT)
    require((data/"session-manifest.json").read_bytes() == h.p.encode(manifest), "manifest changed")
    model = session.audit()
    for ordinal in range(1, 9):
        before, _ = h.a.oracle(h.p, token, session.prefix[:ordinal-1])
        attempt = f"attempt-{ordinal:02d}.json"
        check = f"checkpoint-{ordinal:02d}.json"
        names.update((attempt, check))
        for name, raw in ((attempt, h.p.encode(h.a.attempt(h.p, binding, ordinal, before["head"]))),
                          (check, h.a.checkpoint(h.p, token, binding, session.prefix[:ordinal]))):
            h.j.private_file(data/name)
            require((data/name).stat().st_size == len(raw) and (data/name).read_bytes() == raw,
                    "host artifact audit: " + name)
    require({path.name for path in data.iterdir()} == names, "unexpected evidence layout")
    lines = (root/"stdout.log").read_text().splitlines()
    require(len(lines) == 22 and lines[0] == READY and lines[18] == COMPLETE
            and not (root/"stderr.log").read_bytes(), "outer evidence order or stderr")
    identities = 0
    for seq, line in enumerate(lines[1:18], 1):
        kind = "FINAL-REPLAY" if seq == 17 else "PROPOSE" if seq % 2 else "VERIFY-PREFIX"
        parts = line.split()
        require(parts[:4] == ["PASS", "isolated-exchange", kind, str(seq)]
                and len(parts) == 5 and parts[4].isdigit() and 2 <= int(parts[4]) <= 16,
                "inner exchange evidence order")
        identities += int(parts[4])
    final = sha(h.a.checkpoint(h.p, token, binding, session.prefix))
    require(lines[19:] == [f"OBSERVED INNER EXITS {identities}",
                           f"JOURNAL HEAD SHA256 {model['head']}",
                           f"FINAL CHECKPOINT SHA256 {final}"], "terminal evidence mismatch")
    return model["head"], final, identities


def verify():
    require(QUALIFIED_STORAGE is not None, "no qualified evidence storage binding")
    h = Harness()
    h.r.requirements()
    parent = (Path(pwd.getpwuid(os.getuid()).pw_dir)/".local/state/babyai-research-lab"
              /"exp-g02-f05-r02-f03-b-evidence")
    root = h.d.new_root(parent, h.storage, h.p.OUTPUT)
    print("PRIVATE SYNTHETIC EVIDENCE", root, flush=True)
    fault, session = root/"fault", root/"session"
    fault.mkdir(mode=0o700)
    session.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory(prefix="exp-f05-r02-input-", dir=STAGING_PARENT) as work:
        stage = Path(work)
        pairs, runtime = h.stage(stage)
        staged = h.f.inventory(stage/"learner")
        token = secrets.token_hex(32)  # identity only; no fixture or policy seed
        manifest = {"scope": h.p.SCOPE, "identity": token, "seed": None,
                    "fixture": h.fixture.FIXTURE_ID, "script": h.p.digest(h.a.SCRIPT),
                    "runtime": h.r.inventory_digest(runtime), "learner_root": h.r.inventory_digest(staged),
                    "sources": h.p.digest({str(path.relative_to(BASE.parent)): sha(raw)
                                           for path, raw in h.sources.items()})}
        raw = h.p.encode(manifest)
        h.previous.g.write_source(stage/"manifest.json", raw)
        snapshot = h.f.inventory(stage)
        canary = root/"outside-canary"
        h.write_new(h.j, canary, b"host-only synthetic marker")
        supervise(h, fault, stage, canary, "fault")
        supervise(h, session, stage, canary, "session")
        require(h.f.inventory(stage) == snapshot and h.r.source_inventory(pairs) == runtime
                and canary.read_bytes() == b"host-only synthetic marker", "changed staging evidence")
        h.check_sources()
        head, checkpoint, count = post_audit(h, session, manifest, sha(raw))
        retained = h.size(root)
        require(retained + FILE <= h.p.OUTPUT, "combined retained output")
        h.write_new(h.j, root/"supervisor-acceptance.json", h.p.encode(
            {"scope": h.p.SCOPE, "manifest": sha(raw), "head": head, "checkpoint": checkpoint,
             "observed_inner_exits": count, "retained_before_acceptance": retained}))
        print("MANIFEST SHA256", sha(raw))
        print("JOURNAL HEAD SHA256", head)
        print("FINAL CHECKPOINT SHA256", checkpoint)
        print("RUNTIME-SOURCE INVENTORY SHA256", manifest["runtime"], "files", len(runtime))
        print("STAGED-ROOT INVENTORY SHA256", manifest["learner_root"], "files", len(staged))
        print("RETAINED BYTES BEFORE ACCEPTANCE", retained)
        print("F05-R02 FIXED SYNTHETIC INTEGRATION PASS; EXP-G03 NOT AUTHORIZED")


def main(args):
    try:
        if args == ["--verify-development-only"]:
            verify()
            return 0
        if (len(args) == 11 and args[0] == "--isolated-child" and args[1] in ("fault", "session")
                and Path(__file__).resolve() == INPUT/"sources"/BASE.name/"controller_f03b.py"
                and os.getpid() == 1):
            child(args[1], float(args[2]), args[3], args[4:])
            return 0
        print("EXP-G03 NOT AUTHORIZED; use only --verify-development-only", file=sys.stderr)
    except Exception as exc:
        print("F05-R02 HOLD:", exc, file=sys.stderr, flush=True)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
