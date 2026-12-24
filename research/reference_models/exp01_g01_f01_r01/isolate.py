"""R01: system CPython controller; fixed CPython 3.12 probe; no learner."""
import errno
import hashlib
import os
import pwd
from pathlib import Path
import re
import resource
import shutil
import stat
import subprocess
import sys
import tempfile

BWRAP = "/usr/bin/bwrap"
UNSHARE = "/usr/bin/unshare"
LDD = "/usr/bin/ldd"
CONTROLLER = Path("/usr/bin/python3.13")
LIBSECCOMP = "/usr/lib/x86_64-linux-gnu/libseccomp.so.2"
CONTROLLER_VERSION = (3, 13, 5)
PROBE_VERSION = (3, 12, 16)

def pinned_prefix():
    # Deliberately no command-line or environment override.
    return Path(pwd.getpwuid(os.getuid()).pw_dir) / ".local/opt/cpython-3.12.16"
CLEAN = {"PATH": "/usr/bin:/bin", "LC_ALL": "C"}
NAMESPACES = ("user", "mnt", "pid", "net", "ipc", "uts", "cgroup")
# Fixed allowlist. No socket, clone, fork, mount, ptrace, namespace-changing,
# io_uring, bpf or other non-listed syscalls. execve needed for initial exec.
ALLOW = tuple("""
read write close stat fstat lstat newfstatat statx lseek pread64 readlink
readlinkat getdents64 access faccessat faccessat2 openat open
mmap mprotect munmap brk mremap madvise arch_prctl set_tid_address
set_robust_list rseq futex rt_sigaction rt_sigprocmask rt_sigreturn sigaltstack
getpid getppid gettid getuid geteuid getgid getegid getgroups
getrandom clock_gettime gettimeofday time sched_getaffinity uname
prlimit64 getrlimit fcntl ioctl
getcwd chdir fchdir mkdir mkdirat unlink unlinkat statfs fstatfs
execve exit exit_group
""".split())
MARKERS = {
    *("namespace-" + k for k in NAMESPACES),
    "unprivileged-identity", "zero-capabilities", "no-new-privs", "seccomp-active",
    "environment-cleared", "self-visible", "pid-view-local", "no-inherited-extra-fds",
    "outside-canary-invisible", "inet-socket-denied", "unix-socket-denied",
    "fork-denied", "runtime-readonly", "root-readonly", "private-tmpfs-writable",
    "scratch-present", "scratch-tmpfs-bounded", "proc-readonly", "resource-limits",
    "probe-cpython-3.12.16", "probe-runtime-prefix", "probe-minimal-import-path",
}
LIMIT = 64 * 1024
class Hold(RuntimeError):
    pass

def launch(*args, **kwargs):
    raise Hold("EXP-G03 NOT AUTHORIZED; no exploration or pilot launch")

def requirements():
    if sys.platform != "linux" or os.uname().machine != "x86_64" or os.getuid() == 0 or os.getuid() != os.geteuid():
        raise Hold("requires unprivileged x86_64 Linux")
    check_controller()
    check_tools()

def check_controller():
    if (sys.implementation.name != "cpython" or sys.version_info[:3] != CONTROLLER_VERSION
            or Path(sys.executable).resolve(strict=True) != CONTROLLER.resolve(strict=True)):
        raise Hold("requires Debian system CPython 3.13.5")
    if not sys.flags.isolated or not sys.flags.no_site or not sys.dont_write_bytecode:
        raise Hold("controller requires -I -S -B")

def check_tools():
    for tool in (BWRAP, UNSHARE, LDD, str(CONTROLLER), LIBSECCOMP):
        resolved = Path(tool).resolve(strict=True)
        for path in (resolved, *resolved.parents):
            st = path.stat()
            if st.st_uid != 0 or st.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
                raise Hold("untrusted tool ownership/mode: " + str(path))
        st = resolved.stat()
        if not stat.S_ISREG(st.st_mode) or st.st_mode & (stat.S_ISUID | stat.S_ISGID):
            raise Hold("untrusted executable type/mode: " + tool)

def create_filter(fd):
    import ctypes as C  # controller only; never imported by the probe
    lib = C.CDLL(LIBSECCOMP)
    lib.seccomp_init.argtypes = [C.c_uint32]
    lib.seccomp_init.restype = C.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes = [C.c_char_p]
    lib.seccomp_syscall_resolve_name.restype = C.c_int
    lib.seccomp_rule_add.argtypes = [C.c_void_p, C.c_uint32, C.c_int, C.c_uint]
    lib.seccomp_rule_add.restype = C.c_int
    lib.seccomp_export_bpf.argtypes = [C.c_void_p, C.c_int]
    lib.seccomp_export_bpf.restype = C.c_int
    lib.seccomp_release.argtypes = [C.c_void_p]
    ctx = lib.seccomp_init(0x00050000 | errno.EPERM)
    if not ctx:
        raise Hold("seccomp init failed")
    try:
        for name in ALLOW:
            number = lib.seccomp_syscall_resolve_name(name.encode("ascii"))
            if number < 0 or lib.seccomp_rule_add(ctx, 0x7fff0000, number, 0) != 0:
                raise Hold("seccomp rule failed: " + name)
        if lib.seccomp_export_bpf(ctx, fd) != 0:
            raise Hold("seccomp export failed")
        os.lseek(fd, 0, os.SEEK_SET)
    finally:
        lib.seccomp_release(ctx)

def copy_file(source, dest):
    source = Path(source).resolve(strict=True)
    if not source.is_file():
        raise Hold("not regular file")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        if dest.read_bytes() != source.read_bytes():
            raise Hold("runtime dependency collision")
    else:
        shutil.copyfile(source, dest)
    dest.chmod(0o555 if source.stat().st_mode & 0o111 else 0o444)

def dependencies(source, root):
    # ldd is invoked only on trusted local CPython and its own _socket module.
    result = subprocess.run([LDD, str(source)], env=CLEAN, capture_output=True,
                            text=True, timeout=10, check=True)
    for line in result.stdout.splitlines():
        line = line.strip()
        if line.startswith("linux-vdso.so.1 "):
            continue
        match = re.fullmatch(r"(?:[\w.+-]+ => )?(/[^\s]+) \(0x[0-9a-f]+\)", line)
        if not match:
            raise Hold("unresolved or unexpected ldd line")
        path = Path(match.group(1))
        if str(path).startswith(("/lib/", "/lib64/", "/usr/lib/")):
            dest = root / str(path).lstrip("/")
        elif re.fullmatch(r"libpython3\.12\.so(?:\.1\.0)?", path.name):
            dest = root / "runtime/lib" / path.name
        else:
            raise Hold("non-system dependency: " + str(path))
        copy_file(path, dest)

def runtime_sources(prefix):
    """Select only files from the exact declared trusted local installation."""
    prefix = prefix.resolve(strict=True)
    lib = prefix / "lib/python3.12"
    executable = prefix / "bin/python3.12"
    extdir = lib / "lib-dynload"
    extension = extdir / "_socket.cpython-312-x86_64-linux-gnu.so"
    encodings = sorted((lib / "encodings").glob("*.py"))
    if not encodings or not (lib / "encodings/__init__.py").is_file():
        raise Hold("missing probe encoding package")
    pairs = [(executable, Path("runtime/bin/python3.12")),
             (lib / "os.py", Path("runtime/lib/python3.12/os.py")),
             (extension, Path("runtime/lib/python3.12/lib-dynload") / extension.name)]
    pairs.extend((p, Path("runtime/lib/python3.12/encodings") / p.name) for p in encodings)
    result = []
    for src, dest in pairs:
        resolved = src.resolve(strict=True)
        if not resolved.is_relative_to(prefix) or not resolved.is_file():
            raise Hold("probe source outside pinned prefix or not regular")
        result.append((resolved, dest))
    return result

def source_inventory(pairs):
    return {str(dest): hashlib.sha256(src.read_bytes()).hexdigest() for src, dest in pairs}

def inventory_digest(inventory):
    canonical = "".join(f"{digest}  {path}\n" for path, digest in sorted(inventory.items()))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def stage(root, pairs):
    # No controller sys.executable, sysconfig or _socket import is used here.
    expected = source_inventory(pairs)
    for source, dest in pairs:
        copy_file(source, root / dest)
        if hashlib.sha256((root / dest).read_bytes()).hexdigest() != expected[str(dest)]:
            raise Hold("copy differs from pinned probe source")
    dependencies(pairs[0][0], root)
    dependencies(pairs[2][0], root)
    copy_file(Path(__file__).with_name("probe.py"), root / "probe.py")
    (root / "proc").mkdir()
    (root / "scratch").mkdir()
    root.chmod(0o755)
    for p in root.rglob("*"):
        if p.is_dir():
            p.chmod(0o755)
    if source_inventory(pairs) != expected:
        raise Hold("source inventory changed during staging")
    return expected

def command(root, fd, outer, canary):
    # The outer unshare ALWAYS creates a fresh network namespace, before bwrap.
    # bwrap (without --unshare-net) retains THAT namespace, never the caller's network namespace.
    return [UNSHARE, "--user", "--map-root-user", "--net", "--",
            BWRAP, "--unshare-user", "--unshare-pid", "--unshare-ipc",
            "--unshare-uts", "--unshare-cgroup", "--disable-userns",
            "--assert-userns-disabled", "--uid", "65534", "--gid", "65534",
            "--cap-drop", "ALL", "--as-pid-1", "--new-session", "--die-with-parent",
            "--clearenv", "--setenv", "LD_LIBRARY_PATH", "/runtime/lib", "--setenv", "LC_ALL", "C.UTF-8",
            "--ro-bind", str(root), "/", "--proc", "/proc",
            "--remount-ro", "/proc", "--size", "16777216", "--tmpfs", "/scratch",
            "--chmod", "1777", "/scratch", "--remount-ro", "/",
            "--chdir", "/scratch", "--seccomp", str(fd), "--",
            "/runtime/bin/python3.12", "-I", "-S", "-B", "/probe.py",
            *outer, str(canary)]

def limits():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_FSIZE, (LIMIT, LIMIT))
    resource.setrlimit(resource.RLIMIT_AS, (128*1024*1024,)*2)
    resource.setrlimit(resource.RLIMIT_CPU, (8, 8))
    # No inherited extra descriptors, except the seccomp FD consumed by bwrap.

def validate_report(code, stdout):
    lines = stdout.splitlines()
    expected = {"PASS " + marker for marker in MARKERS}
    if (code != 0 or not lines or lines[-1] != "F01 SYNTHETIC PROBE COMPLETE"
            or len(lines) != len(expected)+1 or set(lines[:-1]) != expected):
        raise Hold("missing/failed/ambiguous probe evidence")

def verify():
    requirements()
    outer = [os.readlink("/proc/self/ns/" + k) for k in NAMESPACES]
    with tempfile.TemporaryDirectory(prefix="exp-f01-") as work:
        base = Path(work)
        root = base / "root"
        root.mkdir()
        canary = base / "outside-canary"
        canary.write_bytes(b"synthetic outside marker")
        pairs = runtime_sources(pinned_prefix())
        source_hashes = stage(root, pairs)
        # Existence and contents of staged files bound for the duration of this
        # cooperative development probe; not a defense against host administrator.
        inventory = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in root.rglob("*") if p.is_file()}
        with tempfile.TemporaryFile() as filt, tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            create_filter(filt.fileno())
            proc = subprocess.run(command(root, filt.fileno(), outer, canary),
                                  env=CLEAN, stdin=subprocess.DEVNULL, stdout=out,
                                  stderr=err, pass_fds=(filt.fileno(),), close_fds=True,
                                  preexec_fn=limits, timeout=20)
            out.seek(0)
            err.seek(0)
            stdout = out.read(LIMIT+1).decode("utf-8", "replace")
            stderr = err.read(LIMIT+1).decode("utf-8", "replace")
            print(stdout, end="")
            if stderr:
                print(stderr, file=sys.stderr, end="")
            validate_report(proc.returncode, stdout)
            if stderr:
                raise Hold("unexpected diagnostic output")
        after = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in root.rglob("*") if p.is_file()}
        if (inventory != after or source_inventory(pairs) != source_hashes
                or canary.read_bytes() != b"synthetic outside marker"):
            raise Hold("staged, probe source, or outside evidence changed")
        print("R01 CONTROLLER CPython 3.13.5; PROBE CPython 3.12.16")
        print("PROBE-SOURCE INVENTORY SHA256", inventory_digest(source_hashes), "files", len(source_hashes))
        print("STAGED-ROOT INVENTORY SHA256", inventory_digest(inventory), "files", len(inventory))
        for path in ("runtime/bin/python3.12",
                     "runtime/lib/python3.12/lib-dynload/_socket.cpython-312-x86_64-linux-gnu.so"):
            print("PROBE-SOURCE SHA256", source_hashes[path], path)
        print("R01 DEVELOPMENT ISOLATION PROBE PASS; EXP-G03 NOT AUTHORIZED")

def main():
    if sys.argv[1:] != ["--verify-development-only"]:
        print("EXP-G03 NOT AUTHORIZED; use only --verify-development-only", file=sys.stderr)
        return 2
    try:
        verify()
    except (OSError, ValueError, ImportError, Hold, subprocess.SubprocessError) as exc:
        print("R01 HOLD: " + str(exc), file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
