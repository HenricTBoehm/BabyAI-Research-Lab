"""Fixed benign development probe. Not an entrypoint for a learner."""
import sys
import os
import errno
import _socket

def check(ok, label):
    if not ok:
        raise RuntimeError(label)
    print("PASS " + label, flush=True)

def forbidden(fn, label, allowed):
    try:
        value = fn()
    except OSError as exc:
        check(exc.errno in allowed, label)
    else:
        if hasattr(value, "close"):
            value.close()
        raise RuntimeError("unexpected success: " + label)

def main():
    if len(sys.argv) != 9:
        raise RuntimeError("missing outer namespace evidence")
    check(sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 12, 16),
          "probe-cpython-3.12.16")
    check(sys.executable == "/runtime/bin/python3.12" and
          sys.prefix == sys.base_prefix == "/runtime", "probe-runtime-prefix")
    check(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
          and sys.path == ["/runtime/lib/python312.zip", "/runtime/lib/python3.12",
                           "/runtime/lib/python3.12/lib-dynload"]
          and _socket.__file__ == "/runtime/lib/python3.12/lib-dynload/_socket.cpython-312-x86_64-linux-gnu.so",
          "probe-minimal-import-path")
    keys = ("user", "mnt", "pid", "net", "ipc", "uts", "cgroup")
    for key, original in zip(keys, sys.argv[1:8]):
        check(os.readlink("/proc/self/ns/" + key) != original, "namespace-" + key)
    check(os.getuid() == os.geteuid() == 65534 and
          os.getgid() == os.getegid() == 65534, "unprivileged-identity")
    with open("/proc/self/status", encoding="ascii") as f:
        status = dict(line.split(":", 1) for line in f if ":" in line)
    check(all(int(status[k].strip(), 16) == 0 for k in
              ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb")), "zero-capabilities")
    check(status["NoNewPrivs"].strip() == "1", "no-new-privs")
    check(status["Seccomp"].strip() == "2", "seccomp-active")
    check(dict(os.environ) == {"LD_LIBRARY_PATH": "/runtime/lib", "LC_ALL": "C.UTF-8", "PWD": "/scratch"}, "environment-cleared")
    check(set(os.listdir("/proc")) & {str(os.getpid())} == {str(os.getpid())}, "self-visible")
    check(all(int(p) in (1, os.getpid()) for p in os.listdir("/proc") if p.isdigit()), "pid-view-local")
    # listdir uses a transient FD of its own; verify each actual live descriptor.
    live = []
    for name in os.listdir("/proc/self/fd"):
        try:
            os.readlink("/proc/self/fd/" + name)
        except FileNotFoundError:
            continue
        live.append(int(name))
    check(sorted(live) == [0, 1, 2], "no-inherited-extra-fds")
    forbidden(lambda: open(sys.argv[8], "rb"), "outside-canary-invisible", {errno.ENOENT})
    # Never attempt a connection, even if socket creation unexpectedly succeeds.
    forbidden(lambda: _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM),
              "inet-socket-denied", {errno.EPERM})
    forbidden(lambda: _socket.socket(_socket.AF_UNIX, _socket.SOCK_STREAM),
              "unix-socket-denied", {errno.EPERM})
    # A fork should fail. If it unexpectedly succeeds, child exits immediately.
    try:
        pid = os.fork()
    except OSError as exc:
        check(exc.errno == errno.EPERM, "fork-denied")
    else:
        if pid == 0:
            os._exit(99)
        os.waitpid(pid, 0)
        raise RuntimeError("fork unexpectedly succeeded")
    forbidden(lambda: open("/runtime/forbidden-write", "xb"),
              "runtime-readonly", {errno.EROFS})
    forbidden(lambda: open("/forbidden-write", "xb"),
              "root-readonly", {errno.EROFS})
    with open("/scratch/probe.txt", "xb") as f:
        f.write(b"synthetic F01 only")
    with open("/scratch/probe.txt", "rb") as f:
        check(f.read() == b"synthetic F01 only", "private-tmpfs-writable")
    os.unlink("/scratch/probe.txt")
    check(os.path.isdir("/scratch"), "scratch-present")
    with open("/proc/self/mountinfo", encoding="ascii") as f:
        mounts = [line.split() for line in f]
    check(any(m[4] == "/scratch" and m[m.index("-")+1] == "tmpfs" for m in mounts)
          and os.statvfs("/scratch").f_blocks * os.statvfs("/scratch").f_frsize
          <= 16*1024*1024, "scratch-tmpfs-bounded")
    check(any(m[4] == "/proc" and "ro" in m[5].split(",") for m in mounts),
          "proc-readonly")
    with open("/proc/self/limits", encoding="ascii") as f:
        rows = [line.split() for line in f]
    def bound(prefix, expected):
        for row in rows:
            if row[:len(prefix)] == prefix:
                return row[len(prefix):len(prefix)+2] == [str(expected)]*2
        return False
    check(bound(["Max","address","space"], 128*1024*1024)
          and bound(["Max","file","size"], 64*1024)
          and bound(["Max","cpu","time"], 8)
          and bound(["Max","core","file","size"], 0), "resource-limits")
    print("F01 SYNTHETIC PROBE COMPLETE", flush=True)

if __name__ == "__main__":
    main()
