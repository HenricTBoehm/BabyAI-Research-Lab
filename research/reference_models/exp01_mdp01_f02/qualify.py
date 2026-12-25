"""Debian entry point for the three fixed probes and one fixed cleanup fault."""

import os
from pathlib import Path
import resource
import sys
import tempfile
import time

from ..exp01_mdp01_f01 import controller as f01
from ..exp01_mdp01_f01 import environment, persistence as store, sources
from . import adapter, contract, linux

HOST_AS = 256 * 1024 * 1024
TOTAL_SECONDS = 75
require = sources.require


def exact_reference(parent, tested):
    # Independent reference, only after the isolated series has completed.
    # Same identity and binding time, separate writer and fresh evidence root.
    ref = f01.SessionController(parent, environment.EIGHT, session=tested.session,
                                clock=lambda: tested.supervision.t0)
    try:
        for n in range(tested.limit):
            ref.step(environment.EIGHT[n][0])
        require(ref.finish() == tested.state, "reference model differs")
    finally:
        if ref.status == "ACTIVE":
            ref.interrupt()
    require(ref.binding_raw == tested.binding_raw, "reference binding differs")
    require(ref.evidence.audit(ref.session, ref.state.head, ref.state.steps)
            == tested.evidence.audit(tested.session, tested.state.head, tested.state.steps),
            "reference receipt sequence differs")
    for n in range(1, tested.limit + 1):
        for name, limit in ((store.intent_name(n), store.INTENT_LIMIT),
                            (store.checkpoint_name(n), store.CHECKPOINT_LIMIT)):
            require(ref.evidence.read(name, limit) == tested.evidence.read(name, limit),
                    f"reference bytes differ: {name}")
    return tested.state.fingerprint()


def session(parent, reference, sandbox, steps, deadline):
    controller = adapter.Session(parent, sandbox, steps=steps, deadline=deadline)
    try:
        for before, _ in environment.EIGHT[:steps]:
            controller.step(before)
        controller.finish()
        fingerprint = exact_reference(reference, controller)
        require(time.monotonic() < deadline, "qualification deadline")
        return {"steps": steps, "session": controller.session, "model": fingerprint,
                "head": controller.state.head, "checkpoint": controller.checkpoint_anchor,
                "wire_bytes": controller.channel.bytes}
    finally:
        if controller.status == "ACTIVE":
            controller.interrupt()


def qualify(parent):
    deadline = time.monotonic() + TOTAL_SECONDS
    require(sys.platform == "linux" and os.getuid() != 0, "unprivileged Linux required")
    require("ID=debian" in Path("/etc/os-release").read_text().splitlines(), "Debian required")
    resource.setrlimit(resource.RLIMIT_AS, (HOST_AS,) * 2)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_CPU, (45, 45))
    require(os.statvfs(parent).f_bavail * os.statvfs(parent).f_frsize >= 80 * 1024 * 1024,
            "insufficient local scratch budget")
    root = Path(tempfile.mkdtemp(prefix="mdp01-f02-", dir=parent))
    print("RETAINED EVIDENCE", root, flush=True)
    journal = sources.load(sources.JOURNAL, sources.verify_sources()[1])
    log = store.Evidence(journal, None, root)
    actual, reference = root / "isolated", root / "reference"
    for path in (actual, reference):
        path.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory(prefix="stage-", dir=root) as work:
        sandbox = linux.Sandbox(Path(work), log)
        staging = {"runtime_sha256": sandbox.r.inventory_digest(sandbox.hashes),
                   "stage_sha256": sandbox.r.inventory_digest(sandbox.staged),
                   "sources_sha256": sandbox.source_hash, "stage_bytes": sandbox.stage_bytes,
                   "stage_files": len(sandbox.staged), "runtime_files": len(sandbox.hashes)}
        log.write("staging.json", store.document(staging, 1024), 1024)
        sandbox.verify_stage()
        sandbox.run(b"", mode="probe", deadline=min(time.monotonic() + 5, deadline),
                    verify=lambda raw: require(raw == contract.PROBE, "probe result mismatch"))
        print("PASS A: kernel and separate process observation", flush=True)
        single = session(actual, reference, sandbox, 1, deadline)
        print("PASS B: one exact commit and checkpoint", flush=True)
        eight = session(actual, reference, sandbox, 8, deadline)
        print("PASS C: eight exact commits and checkpoints", flush=True)
        try:
            sandbox.run(b"", mode="timeout", deadline=min(time.monotonic() + 3, deadline),
                        verify=lambda _: require(False, "withheld READY unexpectedly answered"))
        except sources.Hold as exc:
            fault = sandbox.records[-1]
            require("process deadline" in str(exc) and sandbox.hold and fault["kernel_report"]
                    and fault["learner_pid"] and fault["request_bytes"] == 0
                    and fault["cleanup_complete"] and fault["exitcode"] not in (0, None)
                    and fault["stdout_eof"] and fault["stderr_eof"] and not fault["accepted"],
                    "timeout with proven cleanup not established")
        else:
            raise sources.Hold("timeout unexpectedly accepted")
        sandbox.verify_stage()
        require(time.monotonic() < deadline and sandbox.count == 20
                and all(record["accepted"] and record["cleanup_complete"]
                        for record in sandbox.records[:-1]), "process series or deadline incomplete")
        for index, digest in enumerate(sandbox.record_hashes, 1):
            require(sources.sha(log.read(f"process-{index:02d}.json", linux.REPORT_LIMIT)) == digest,
                    "process evidence changed before acceptance")
        summary = {"kind": "FIXED-SYNTHETIC-DEBIAN", "single": single, "eight": eight,
                   "process_sha256": sandbox.record_hashes, "staging": staging,
                   "timeout_cleanup": True}
    log.write("accepted.json", store.document(summary, store.RECEIPT_LIMIT), store.RECEIPT_LIMIT)
    print("PASS fixed Debian qualification; no exploration authorization", flush=True)


def main(argv):
    if argv != ["--verify-development-only"]:
        print("EXP-G03 NOT AUTHORIZED", file=sys.stderr)
        return 2
    try:
        qualify(Path("/tmp/opencode"))
    except (Exception, KeyboardInterrupt) as exc:
        print(f"MDP01-F02 HOLD: {exc}", file=sys.stderr)
        return 2
    return 0
