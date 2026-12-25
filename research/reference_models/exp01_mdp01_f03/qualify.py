"""Serial ext4 fixtures and exactly one isolated F02 eight-step comparison."""

import os
from pathlib import Path
import re
import resource
import sys
import tempfile
import time
from unittest.mock import patch

from ..exp01_mdp01_f01 import communication as wire, environment, persistence as legacy, sources
from ..exp01_mdp01_f02 import linux, qualify as reference
from . import adapter, storage, test_persistence

TOTAL = 50
REQUIRE_STAGE = "cf19dc70a5ed702a47b8fc0cbc750a4b60a47f2feebff01ba7d02fbf372eb7ec"
require = sources.require


class ProcessReports:
    def __init__(self, journal, root):
        self.journal, self.root, self.next = journal, root, 1

    def write(self, name, raw, limit):
        require(self.next <= storage.STEP_LIMIT * 2 and name == f"process-{self.next:02d}.json"
                and limit == linux.REPORT_LIMIT, "process report slot exceeded")
        self.next += 1
        storage.case_document(self.journal, self.root, name, raw)

    def read(self, name, limit):
        require(re.fullmatch(r"process-(0[1-9]|1[0-6])\.json", name)
                and limit == linux.REPORT_LIMIT, "invalid process report read")
        return storage.read(self.journal, self.root / name)


def bounded_stage(work, reports):
    """Reserve each staged file before its first write, including ELF dependencies."""
    _, files = linux.pinned()
    r = sources.load(linux.MODELS / "exp01_g01_f01_r01/isolate.py", files)
    g = sources.load(linux.MODELS / "exp01_g02_f01/isolate_learner.py", files)
    original_copy, original_write = r.copy_file, g.write_source
    names = set()
    size = 0

    def reserve(dst, count):
        nonlocal size
        require(dst.is_relative_to(work / "root") and ".." not in dst.parts,
                "stage destination outside private work directory")
        if dst not in names:
            require(len(names) < 256 and size + count <= linux.STAGING_BYTES, "stage write bound")
            names.add(dst)
            size += count

    def copy(src, dst):
        reserve(dst, src.resolve(strict=True).stat().st_size)
        original_copy(src, dst)

    def write(dst, raw):
        reserve(dst, len(raw))
        original_write(dst, raw)

    with (storage.file_limit(linux.STAGING_BYTES), patch.object(r, "copy_file", copy),
          patch.object(g, "write_source", write)):
        sandbox = linux.Sandbox(work, reports)
    require(len(names) == len(sandbox.staged) and size == sandbox.stage_bytes
            and sandbox.r.inventory_digest(sandbox.staged) == REQUIRE_STAGE, "stage inventory differs")
    return sandbox


def integrated(location, root, deadline):
    data, expected, process = (root / name for name in ("data", "reference", "process"))
    for path in (data, expected, process):
        path.mkdir(mode=0o700)
    location.journal.fsync_dir(root)
    reports = ProcessReports(location.journal, process)
    with tempfile.TemporaryDirectory(prefix="stage-", dir=root) as work:
        sandbox = bounded_stage(Path(work), reports)
        sandbox.verify_stage()
        with storage.file_limit(storage.FILE_LIMIT):
            run = adapter.Session(location, data, sandbox, steps=storage.STEP_LIMIT,
                                  deadline=deadline)
            try:
                for before, _ in environment.EIGHT:
                    run.step(before)
                actual = run.finish()
                restored = adapter.reopen(location, data, run.terminal_sha)
                require(restored == actual, "reopened isolated model differs")
                fingerprint = reference.exact_reference(expected, run)
                require(restored.fingerprint() == fingerprint, "F01 reference fingerprint differs")
            finally:
                if run.status == "ACTIVE":
                    run.interrupt()
        sandbox.verify_stage()
        require(sandbox.count == 16 and len(sandbox.record_hashes) == 16 and not sandbox.hold
                and all(r["accepted"] and r["cleanup_complete"] and r["launcher_group_empty"]
                        and r["stdout_eof"] and r["stderr_eof"] and r["stdin_closed"]
                        and r["exitcode"] == 0 and r["seq"] == index
                        and r["session"] == actual.manifest and r["stderr_bytes"] == 0
                        for index, r in enumerate(sandbox.records)), "incomplete isolated trial")
        # Rebind each observed process to the persisted request/response pair.
        for index, digest in enumerate(sandbox.record_hashes):
            raw = reports.read(f"process-{index + 1:02d}.json", linux.REPORT_LIMIT)
            report = location.journal.parse_canonical(raw.decode().rstrip("\n"))
            ordinal = index // 2 + 1
            name, key, limit = ((legacy.intent_name(ordinal), "proposal", legacy.INTENT_LIMIT)
                                if index % 2 == 0 else
                                (legacy.checkpoint_name(ordinal), "update", legacy.CHECKPOINT_LIMIT))
            entry = location.journal.parse_canonical(run.evidence.read(name, limit).decode().rstrip("\n"))
            require(sources.sha(raw) == digest
                    and report["request_sha256"] == sources.sha(wire.encode(entry["request"]))
                    and report["response_sha256"] == sources.sha(wire.encode(entry[key])),
                    "process report is not bound to persisted frames")
        require(time.monotonic() < deadline, "integrated test deadline exceeded")
        return {"session": run.session, "terminal_sha256": run.terminal_sha,
                "state": wire.model_data(run.model, restored), "model": fingerprint,
                "checkpoints": [sources.sha(run.evidence.read(legacy.checkpoint_name(n),
                                                            legacy.CHECKPOINT_LIMIT))
                                for n in range(1, storage.STEP_LIMIT + 1)],
                "process_sha256": sandbox.record_hashes, "stage_bytes": sandbox.stage_bytes,
                "stage_files": len(sandbox.staged), "stage_sha256": REQUIRE_STAGE,
                "max_processes_observed": max(len(r["processes"]) for r in sandbox.records),
                "max_exchange_ms": max((r["elapsed_ns"] + 999999) // 1000000 for r in sandbox.records)}


def qualify():
    started = time.monotonic()
    deadline = started + TOTAL
    resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024,) * 2)
    resource.setrlimit(resource.RLIMIT_CPU, (40, 40))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.umask(0o077)
    location = storage.Location()
    suite, preflight = location.new("suite")
    print("RETAINED EVIDENCE", suite, flush=True)
    hashes = {}

    def save(name, value):
        raw = legacy.document(value, storage.DOCUMENT)
        storage.case_document(location.journal, suite, name, raw)
        hashes[name] = sources.sha(raw)

    save("preflight.json", preflight)
    try:
        for case in (*(f"T{n:02}" for n in range(1, 19)), "integrated"):
            require(time.monotonic() < deadline, "suite deadline")
            root, preflight = location.new(case)
            print(case, root.name, flush=True)
            result = (integrated(location, root, deadline) if case == "integrated"
                      else test_persistence.run_case(location, root, deadline, case))
            save(f"{case}.json", {"root": root.name, "preflight": preflight, "result": result})
            print(f"PASS {case}", flush=True)
    except BaseException as exc:
        save("hold.json", {"case": case, "type": type(exc).__name__, "detail": str(exc)[:320],
                           "notes": [note[:320] for note in getattr(exc, "__notes__", [])[:3]],
                           "prior": hashes})
        raise
    save("accepted.json", {"files": hashes.copy(), "sources_sha256": location.source,
                           "elapsed_ms": int((time.monotonic() - started) * 1000),
                           "exploration": "NOT AUTHORIZED"})


def main(argv):
    if argv != ["--verify-development-only"]:
        print("EXP-G03 NOT AUTHORIZED", file=sys.stderr)
        return 2
    try:
        qualify()
    except (Exception, KeyboardInterrupt) as exc:
        print(f"MDP01-F03 HOLD: {exc}", file=sys.stderr)
        return 2
    return 0
