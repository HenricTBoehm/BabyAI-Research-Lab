"""Fixed read-only R01 payload. No fixture, controller, journal or receipt imports."""

import hashlib
import os
import stat
import sys
import types


def load(name, path):
    module = types.ModuleType(name)
    module.__file__ = path
    sys.modules[name] = module
    with open(path, "rb") as source:
        exec(compile(source.read(), path, "exec"), module.__dict__)
    return module


def main():
    if os.getpid() != 1 or len(sys.argv) != 10:
        return 2
    mode = sys.argv.pop()
    load("_probe", "/r01_probe.py").main()
    model = load("_learner", "/learner.py")
    contract = load("_contract", "/contract.py")
    # F01 communication.py needs only these three names from its host-side
    # source loader. Do not mount that loader (or a subprocess-capable stdlib).
    package = types.ModuleType("_mdp01")
    package.__path__ = []
    sys.modules[package.__name__] = package
    sources = types.ModuleType("_mdp01.sources")
    sources.Hold, sources.require = model.Hold, model.require
    sources.sha = lambda raw: hashlib.sha256(raw).hexdigest()
    sys.modules[sources.__name__] = sources
    wire = load("_mdp01.communication", "/communication.py")
    model.require(all(stat.S_ISFIFO(os.fstat(fd).st_mode) for fd in (0, 1, 2)), "not pipes")
    model.require(not any(os.path.exists(path) for path in (
        "/home", "/tmp", "/usr/bin", "/environment.py", "/fixture.py",
        "/controller.py", "/journal", "/journal.sqlite3", "/receipts",
    )), "private path visible")
    with open("/proc/self/mountinfo", encoding="ascii") as info:
        mounts = [line.split() for line in info]
    model.require(sorted(row[4] for row in mounts) == ["/", "/proc", "/scratch"],
                  "unexpected mount topology")
    model.require(all(("rw" in row[5].split(",")) == (row[4] == "/scratch") for row in mounts),
                  "unexpected writable mount")
    with open("/proc/self/status", encoding="ascii") as info:
        model.require("Threads:\t1\n" in info.readlines(), "multiple learner threads")
    os.write(1, contract.PRIVATE)
    if mode == "timeout":
        # Fixed test fault: withhold READY and wait for EOF. Never take a request.
        model.require(os.read(0, 1) == b"", "input during withheld READY")
        return 2
    model.require(mode in ("probe", "exchange"), "invalid fixed worker mode")
    os.write(1, contract.READY)
    data = bytearray()
    while True:
        part = os.read(0, wire.FRAME_BYTES + 1 - len(data))
        if not part:
            break
        data.extend(part)
        model.require(len(data) <= wire.FRAME_BYTES, "input exceeds bound")
    if mode == "probe":
        model.require(not data, "model input during isolation probe")
        reply = contract.PROBE
    else:
        reply = contract.answer(wire, model, bytes(data))
    model.require(os.write(1, reply) == len(reply), "short reply")
    return 0


if __name__ == "__main__":
    try:
        result = main()
    except Exception as exc:
        print("MDP01-F02 WORKER HOLD:", str(exc)[:240], file=sys.stderr)
        result = 2
    sys.exit(result)
