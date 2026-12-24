"""One bounded prefix exchange in the existing isolated R01 learner."""
import hashlib
import os
import stat
import sys
import types


PINS = {
    "/r01_probe.py": "c30daf5e425cdd060f1aaf0e0b91e6cf20ca2ba6edf465c659261791bdb1c7c6",
    "/learner.py": "f22a4218720857819b98ece9c23b0a37eeeebcede0d3fe9211cb5d31a5a2fe99",
    "/protocol.py": "a4838e37fa34570ada84dbcd540f790fcf9c5c8ebd4cdcb48f6dde18e36120df",
}


def load(path):
    with open(path, "rb") as stream:
        raw = stream.read()
    if hashlib.sha256(raw).hexdigest() != PINS[path]:
        raise RuntimeError("worker source pin mismatch")
    module = types.ModuleType("_r02_" + path[1:-3])
    module.__file__ = path
    sys.modules[module.__name__] = module
    exec(compile(raw, path, "exec"), module.__dict__)
    return module


def main():
    if os.getpid() != 1 or sys.executable != "/runtime/bin/python3.12" or len(sys.argv) != 9:
        return 2
    load("/r01_probe.py").main()
    p, learner = load("/protocol.py"), load("/learner.py")
    p.require(all(stat.S_ISFIFO(os.fstat(fd).st_mode) for fd in (0, 1)), "anonymous pipes required")
    p.require(not any(os.path.exists(path) for path in
                      ("/fixture.py", "/adapter.py", "/controller.py", "/home", "/usr",
                       "/journal", "/receipts", "/evidence", "/input")), "private input visible")
    print("G02-F02 READY", flush=True)
    data = sys.stdin.buffer.read(p.MAX_FRAME+1)
    req = p.parse(data)
    token = req["token"]
    m = p.manifest(token)
    state = learner.initial(p.digest(m), p.digest(["F02-GENESIS", m]))
    for payload, head in p.records(token, req["prefix"]):
        i = payload["intent"]
        frame = learner.committed_frame(state, i["ordinal"], i["action"], i["before"],
                                        payload["after"], i["identity"], head)
        state, _ = learner.handle(state, frame)
    action = None
    if req["kind"] == "PROPOSE":
        unchanged, result = learner.handle(state, learner.proposal_frame(state, req["observation"]))
        p.require(unchanged is state, "proposal mutated state")
        action = learner.decode(result)["action"]
    raw = p.encode(p.response(req, state.head, state.fingerprint(), action))
    p.require(os.write(1, raw) == len(raw), "short response")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        print("F05-R02 LEARNER HOLD", file=sys.stderr)
        sys.exit(2)
