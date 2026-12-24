"""Prepared single start and readiness diagnostic. No experience path."""
import hashlib
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import time
import types

BASE = Path(__file__).resolve().parent
OLD = BASE.parent/"exp01_g02_f05_r02/controller.py"
DIAGNOSTICS = BASE/"diagnostics.py"
PINS = {
    OLD: "9488e33a46a29e39a092c0bc5c23925885f508cab3c874f272da6706baf8cab4",
    DIAGNOSTICS: "d448a572fb2e247c0aa69588458e9ade646c19d65263624a653ce53ce5daf2ca",
}
HOST_ARGUMENT = "--verify-start-diagnostic-only"
CHILD_ARGUMENT = "--isolated-start-diagnostic"
STAGED_ENTRY = Path("/input/sources")/BASE.name/"start_diagnostic.py"
DIAGNOSTIC_FILE = "inner-start-diagnostic.json"


def load():
    modules = []
    for path, digest in PINS.items():
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise RuntimeError("start diagnostic source pin: " + path.name)
        name = "_r02_start_" + path.stem
        module = types.ModuleType(name)
        module.__file__ = str(path)
        sys.modules[name] = module
        exec(compile(raw, str(path), "exec"), module.__dict__)
        modules.append(module)
    return modules


def child(deadline, canary, namespaces):
    old, d = load()
    h = old.Harness()
    h.r.check_controller()
    old.require(time.monotonic() < deadline and len(namespaces) == 7, "invalid diagnostic deadline")
    old.outer_checks(h, namespaces, canary)
    print(old.READY, flush=True)
    old.require(sys.stdin.buffer.read(4) == b"GO\n" and time.monotonic() < deadline,
                "missing host diagnostic handshake")
    root = old.INPUT/"learner"
    initial = h.f.inventory(root)
    with tempfile.TemporaryFile(dir="/scratch") as filt:
        def launch():
            h.r.create_filter(filt.fileno())
            command = h.r.command(root, filt.fileno(), old.namespaces(h.r), old.INPUT/"canary")
            return subprocess.Popen(command, env=h.r.CLEAN, stdin=subprocess.PIPE,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    pass_fds=(filt.fileno(),), preexec_fn=h.r.limits,
                                    start_new_session=True, bufsize=0)

        def validate(markers):
            h.r.validate_report(0, markers.decode("ascii"))

        def publish(result):
            h.write_new(h.j, old.EVIDENCE/DIAGNOSTIC_FILE, h.p.canonical(result)+b"\n", old.FILE)

        result = d.diagnose(launch, validate, deadline, publish)
    h.check_sources()
    old.require(h.f.inventory(root) == initial, "inner staged inventory changed")
    old.require(result["reason"] == "observed-no-request" and "capture_failure" not in result
                 and not result["cleanup"]["error"]
                 and not result["cleanup"]["deadline_reached"]
                and result["cleanup"]["tracked_exit_verified"]
                and result["cleanup"]["launcher"]["kind"] != "not-observed"
                and result["streams"]["stdout"]["eof"] and result["streams"]["stderr"]["eof"]
                and not result["streams"]["stdout"]["truncated"]
                and not result["streams"]["stderr"]["bytes"], "inner start diagnostic HOLD")
    # Check that cleanup did not hide late or additional stdout.
    import base64
    raw = base64.b64decode(result["streams"]["stdout"]["base64"], validate=True)
    old.require(raw.endswith(d.READY), "missing final READY")
    validate(raw[:-len(d.READY)])
    print("DIAGNOSTIC READY OBSERVED; NO REQUEST SENT", flush=True)


def command(old, h, stage, evidence, canary, filt, deadline):
    args, child_args = old.outer_command(h, stage, evidence, canary, filt, "session", deadline)
    index = args.index("--isolated-child")
    args[index-1:index+2] = [str(STAGED_ENTRY), CHILD_ARGUMENT]
    return args, args[args.index(child_args[0]):]


def stop_outer(old, observer, proc, init, launcher_fd):
    # A launcher exit does not prove that the separately bound init exited.
    old.kill(init, observer)
    if proc.poll() is None:
        if launcher_fd is None:
            proc.kill()
        elif init is None:
            old.kill(launcher_fd, observer)
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            old.kill(launcher_fd, observer)
            proc.wait(timeout=3)
    if init is not None and not observer.exited(init):
        wait = select.poll()
        wait.register(init, select.POLLIN)
        wait.poll(3000)
        old.require(observer.exited(init), "outer diagnostic namespace init exit unverified")


def supervise(old, h, directory, stage, canary):
    observer = h.previous.old
    evidence = directory/"data"
    evidence.mkdir(mode=0o700)
    out, err = directory/"stdout.log", directory/"stderr.log"
    init = launcher_fd = None
    with (tempfile.TemporaryFile(dir=old.EVIDENCE_PARENT) as filt, out.open("xb") as stdout,
          err.open("xb") as stderr):
        out.chmod(0o600)
        err.chmod(0o600)
        old.outer_filter(h.r, filt.fileno())
        deadline = time.monotonic()+old.WALL
        args, child_args = command(old, h, stage, evidence, canary, filt.fileno(), deadline)
        proc = subprocess.Popen(args, env=h.r.CLEAN, stdin=subprocess.PIPE, stdout=stdout,
                                stderr=stderr, pass_fds=(filt.fileno(),), preexec_fn=old.limits,
                                start_new_session=True)
        try:
            launcher_fd = os.pidfd_open(proc.pid)
            while True:
                old.check_budget(h, directory, deadline, 2*1024*1024)
                if out.read_bytes().startswith((old.READY+"\n").encode()):
                    break
                old.require(proc.poll() is None, "outer diagnostic exited before handshake")
                time.sleep(.01)
            init, _ = old.observe(h, proc, child_args, "session", deadline)
            old.check_budget(h, directory, deadline)
            old.require(proc.stdin.write(b"GO\n") == 3, "diagnostic handshake failed")
            proc.stdin.close()
            while proc.poll() is None:
                old.check_budget(h, directory, deadline)
                time.sleep(.02)
            old.check_budget(h, directory, deadline)
            old.require(proc.returncode == 0 and observer.exited(init) and not err.read_bytes()
                        and out.read_text().splitlines() ==
                        [old.READY, "DIAGNOSTIC READY OBSERVED; NO REQUEST SENT"],
                        "outer or inner start diagnostic HOLD")
            old.require({path.name for path in evidence.iterdir()} == {DIAGNOSTIC_FILE},
                        "unexpected diagnostic artifacts")
            h.j.private_file(evidence/DIAGNOSTIC_FILE)
        finally:
            primary = sys.exception()
            try:
                stop_outer(old, observer, proc, init, launcher_fd)
            except Exception as exc:
                if primary is None:
                    raise
                primary.add_note(f"Outer diagnostic cleanup failed: {exc}")
            finally:
                proc.stdin.close()
                for fd in (init, launcher_fd):
                    if fd is not None:
                        os.close(fd)


def verify_start_only():
    old, _ = load()
    h = old.Harness()
    h.r.requirements()
    root = Path(tempfile.mkdtemp(prefix="exp-f05-r02-inner-start-", dir=old.EVIDENCE_PARENT))
    print("PRIVATE START DIAGNOSTIC EVIDENCE", root, flush=True)
    with tempfile.TemporaryDirectory(prefix="exp-f05-r02-diagnostic-input-",
                                     dir=old.EVIDENCE_PARENT) as work:
        stage = Path(work)
        pairs, inventory = h.stage(stage)
        dest = stage/"sources"/BASE.name
        dest.mkdir()
        own = {path: path.read_bytes() for path in (Path(__file__), DIAGNOSTICS)}
        old.require(hashlib.sha256(own[DIAGNOSTICS]).hexdigest() == PINS[DIAGNOSTICS],
                    "diagnostic source changed")
        for path, raw in own.items():
            h.previous.g.write_source(dest/path.name, raw)
        initial = h.f.inventory(stage)
        canary = root/"outside-canary"
        h.write_new(h.j, canary, b"host-only synthetic marker")
        supervise(old, h, root, stage, canary)
        h.check_sources()
        old.require(h.f.inventory(stage) == initial and h.r.source_inventory(pairs) == inventory
                    and canary.read_bytes() == b"host-only synthetic marker"
                    and all(path.read_bytes() == raw for path, raw in own.items()),
                    "diagnostic sources or staging changed")
    print("START DIAGNOSTIC COMPLETE; NO EXPERIENCE; EXP-G03 NOT AUTHORIZED")


def main(args):
    try:
        if args == [HOST_ARGUMENT]:
            verify_start_only()
            return 0
        if (len(args) == 10 and args[0] == CHILD_ARGUMENT
                and Path(__file__).resolve() == STAGED_ENTRY and os.getpid() == 1):
            child(float(args[1]), args[2], args[3:])
            return 0
        print("EXP-G03 NOT AUTHORIZED; no session or direct launch", file=sys.stderr)
    except Exception as exc:
        print("INNER START DIAGNOSTIC HOLD:", exc, file=sys.stderr)
        for note in getattr(exc, "__notes__", ()):
            print(note, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
