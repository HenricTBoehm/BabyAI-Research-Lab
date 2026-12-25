"""Commit-bound F02 endpoint on fresh F03 evidence. No writer reopening."""

import os
import re
import sqlite3
import threading
import time

from ..exp01_mdp01_f01 import communication as wire, controller as f01, environment
from ..exp01_mdp01_f01 import persistence as legacy, sources, supervision
from ..exp01_mdp01_f02 import adapter as f02
from . import storage

launch, resume = f01.launch, f01.resume
require, sha = sources.require, sources.sha


class Session:
    """Controller only. The F02 learner receives a frame and model cells over pipes."""

    def __init__(self, location, case, sandbox, *, steps, deadline):
        require(type(steps) is int and steps in (1, storage.STEP_LIMIT), "fixed synthetic cases only")
        self.location, self.case, self.limit, self.deadline = location, case, steps, deadline
        self._owner = (os.getpid(), threading.get_ident())
        self.supervision = supervision.Supervision()
        self.status, self.phase, self._busy, self.attempts = "HOLD", "initialization", False, 0
        self._writer = self._endpoint = None
        self.environment = environment.FixedEnvironment(environment.EIGHT)
        self.session = f01.session_identity()
        self.source_hash, files = sources.verify_sources()
        self.journal, self.model = location.journal, sources.load(sources.LEARNER, files)
        self.manifest = self.journal.manifest(self.session)
        self.state = self.model.initial(self.journal.digest(self.manifest),
                                        self.journal.genesis(self.manifest))
        # Keep the exact F01 binding for byte comparison with the unchanged reference.
        self.binding_raw = legacy.document({
            "version": legacy.VERSION, "session": self.session, "seed": None,
            "mode": "FIXED-SYNTHETIC", "source_manifest_sha256": self.source_hash,
            "fixture_sha256": sha(wire.canonical(environment.EIGHT)), "wire": wire.VERSION,
            "policy": self.model.POLICY, "genesis_head": self.state.head,
            "genesis_model_sha256": self.state.fingerprint(), "max_attempts": wire.STEPS,
            "t0_ns": self.supervision.t0, "work_ns": supervision.WORK,
            "cleanup_ns": supervision.CLEANUP, "total_ns": supervision.TOTAL,
        }, legacy.BINDING_LIMIT)
        self.binding = self.checkpoint_anchor = sha(self.binding_raw)
        self.evidence = storage.Evidence(location, case / self.session, steps)
        self.session_raw = self._session_document()
        self.sqlite_raw = None
        self.terminal_sha = None
        self._work()
        with location.checked(case) as (fd, _):
            require(not os.listdir(fd), "case must be fresh and empty")
        try:
            storage.case_document(self.journal, case, "session.json", self.session_raw)
            self.evidence.root.mkdir(mode=0o700)
            self._writer = self.evidence.initialize(self.session, self.binding_raw)
            self.sqlite_raw = sqlite_document(self.evidence.settings)
            storage.case_document(self.journal, case, "sqlite.json", self.sqlite_raw)
            self._endpoint = f02.ProcessEndpoint(self, sandbox, deadline)
            self.channel = wire.Channel(self._endpoint, self.supervision)
            self._work()
            self.status, self.phase = "ACTIVE", "ready"
        except BaseException as exc:
            self._fail(exc)
            raise

    def _session_document(self):
        return legacy.document({
            "version": storage.VERSION, "case": self.case.name, "session": self.session,
            "source_manifest_sha256": self.location.source, "binding_sha256": self.binding,
            "mode": "FIXED-SYNTHETIC", "seed": None, "steps": self.limit,
            "sqlite_policy": storage.SQLITE, "file_bytes": storage.FILE_LIMIT,
            "logical_bytes_ceiling": storage.SESSION_BYTES,
        }, storage.DOCUMENT)

    def _work(self):
        self.supervision.work()
        require(time.monotonic() < self.deadline, "F03 qualification deadline")

    def _check_documents(self):
        require(storage.read(self.journal, self.case / "session.json") == self.session_raw
                and storage.read(self.journal, self.case / "sqlite.json") == self.sqlite_raw,
                "F03 session or SQLite evidence changed")

    def _active(self):
        require(self._owner == (os.getpid(), threading.get_ident())
                and self.status == "ACTIVE" and not self._busy, "F03 session held, closed or busy")

    def step(self, before):
        self._active()
        self._busy = True
        try:
            self._work()
            require(self.attempts < self.limit, "F03 step ceiling")
            self.attempts += 1
            return self._step(before)
        except BaseException as exc:
            self._fail(exc)
            raise
        finally:
            self._busy = False

    def _step(self, before):
        e, s, m = self.evidence, self.state, self.model
        n = self.attempts
        self.phase = "prior-prefix"
        with self.location.checked(e.root):
            self._check_documents()
            require(f01.replay(e, m, self.session, self.binding_raw, s.head, s.steps,
                               environment.EIGHT, self.checkpoint_anchor) == s,
                    "accepted prefix changed")
        self.phase = "prediction"
        require(before == self.environment.before(n), "unexpected public observation")
        req, expected = f01.proposal_frames(m, s, before)
        reply = self.channel.exchange(req)
        require(reply == expected, "proposal differs from F01 reference")
        action = wire.decode(reply)["body"]["action"]
        intent = self.journal.make_intent(self.manifest, n, s.head, action, before)
        raw = legacy.document(legacy.intent_doc(self.binding, self.checkpoint_anchor,
                                               intent, req, reply), legacy.INTENT_LIMIT)
        name = legacy.intent_name(n)
        e.write(name, raw, legacy.INTENT_LIMIT)
        require(e.read(name, legacy.INTENT_LIMIT) == raw, "intent readback mismatch")

        self.phase = "pending"
        self._work()
        after = self.environment.take(n, before, action)
        with storage.file_limit(storage.FILE_LIMIT):
            e.verify_settings(self._writer)
            require(self._writer.prepare(action, before) == intent, "durable pending intent differs")
            self.phase = "commit"
            self._writer.confirm(intent, after)
            e.verify_settings(self._writer)

        self.phase = "commit-verification"
        e.sync_commit(n)
        head = legacy.CommitGate(e, self.session, intent, raw).authorize(after)
        self._work()
        self.phase = "model-update"
        updated, req, expected = f01.update_frames(m, s, intent, after, head)
        reply = self.channel.exchange(req)
        require(reply == expected, "update or model differs from F01 reference")
        e.audit(self.session, head, n)
        self._work()
        self.phase = "checkpoint"
        checkpoint = legacy.document(legacy.checkpoint_doc(self.binding, raw, head, req, reply),
                                     legacy.CHECKPOINT_LIMIT)
        e.publish(n, checkpoint)
        self.phase = "checkpoint-verification"
        with self.location.checked(e.root):
            require(f01.replay(e, m, self.session, self.binding_raw, head, n,
                               environment.EIGHT, sha(checkpoint)) == updated,
                    "published checkpoint or head differs")
        self._work()
        self.state, self.checkpoint_anchor = updated, sha(checkpoint)
        self.phase = "ready"
        return updated

    def _close(self):
        try:
            if self._endpoint is not None:
                self._endpoint.close()
        finally:
            if self._writer is not None:
                with storage.file_limit(storage.FILE_LIMIT):
                    self._writer.close()

    def _terminal(self, status, error, closed):
        raw = legacy.document({
            "version": storage.VERSION, "session": self.session, "status": status,
            "session_sha256": sha(self.session_raw), "phase": self.phase, "closed": closed,
            "sqlite_sha256": sha(self.sqlite_raw) if self.sqlite_raw is not None else None,
            "attempts": self.attempts, "steps": self.state.steps, "head": self.state.head,
            "checkpoint_sha256": self.checkpoint_anchor, "model": self.state.fingerprint(),
            "exchanges": self.channel.exchanges if hasattr(self, "channel") else 0,
            "error": error,
        }, storage.DOCUMENT)
        with self.location.checked(self.case):
            storage.case_document(self.journal, self.case, "terminal.json", raw)
        self.terminal_sha = sha(raw)

    def _fail(self, exc):
        self.status = "HOLD"
        closed = False
        try:
            self._close()
            closed = True
        except Exception as cleanup:
            exc.add_note(f"F03 close failed: {cleanup}")
        try:
            error = {"type": type(exc).__name__, "detail": str(exc)[:320],
                     "errno": getattr(exc, "errno", None)}
            self._terminal("HOLD", error, closed)
        except Exception as evidence:
            exc.add_note(f"F03 failure evidence could not be completed: {evidence}")
        return closed and self.terminal_sha is not None

    def interrupt(self):
        self._active()
        exc = sources.Hold("synthetic interrupt")
        if not self._fail(exc):
            raise exc

    def finish(self):
        self._active()
        self.status, self.phase = "HOLD", "close-and-replay"
        try:
            self._work()
            require(self.state.steps == self.limit and self._endpoint.sequence == 2 * self.limit,
                    "incomplete synthetic exchange series")
            self._close()
            require(storage.pinned()[0] == self.location.source, "F03 sources changed")
            with self.location.checked(self.evidence.root):
                self._check_documents()
                result = f01.replay(self.evidence, self.model, self.session, self.binding_raw,
                                    self.state.head, self.limit, environment.EIGHT,
                                    self.checkpoint_anchor)
            require(result == self.state, "closed session model differs")
            self._work()
        except BaseException as exc:
            self._fail(exc)
            raise
        # The exclusive terminal publication is attempted once (including on I/O failure).
        self._terminal("COMPLETE", None, True)
        self.status = "COMPLETE"
        return result


def sqlite_document(effective):
    return legacy.document(
        {"sqlite": sqlite3.sqlite_version, "effective": effective, "isolation_level": None,
         "autocommit_control": "LEGACY", "begin": "BEGIN IMMEDIATE", "end": "COMMIT"},
        storage.DOCUMENT)


def reopen(location, case, expected_terminal_sha):
    """Only read-only reconstruction, against a caller-held terminal anchor."""
    j = location.journal
    with location.checked(case):
        required = {"session.json", "terminal.json", "sqlite.json"}
        require(required <= {p.name for p in case.iterdir()}, "missing F03 closure evidence")
        raw = storage.read(j, case / "terminal.json")
        require(sha(raw) == expected_terminal_sha, "terminal anchor differs")
        terminal = j.parse_canonical(raw.decode("ascii").removesuffix("\n"))
        raw = storage.read(j, case / "session.json")
        manifest = j.parse_canonical(raw.decode("ascii").removesuffix("\n"))
        session, count = manifest["session"], manifest["steps"]
        require(re.fullmatch(r"EXP-F02-SYNTHETIC-MDP01-[0-9A-F]{32}", session)
                and type(count) is int and count in (1, storage.STEP_LIMIT)
                and manifest["version"] == terminal["version"] == storage.VERSION
                and manifest["source_manifest_sha256"] == storage.pinned()[0] == location.source
                and manifest["case"] == case.name and manifest["mode"] == "FIXED-SYNTHETIC"
                and manifest["seed"] is None and manifest["sqlite_policy"] == storage.SQLITE
                and manifest["file_bytes"] == storage.FILE_LIMIT
                and manifest["logical_bytes_ceiling"] == storage.SESSION_BYTES
                and terminal["session"] == session and terminal["session_sha256"] == sha(raw)
                and terminal["status"] == "COMPLETE" and terminal["closed"] is True
                and terminal["phase"] == "close-and-replay" and terminal["error"] is None
                and terminal["steps"] == terminal["attempts"] == count
                and terminal["exchanges"] == 2 * count, "incomplete or unbound F03 closure")
        require({p.name for p in case.iterdir()} == required | {session}, "unexpected case artifact")
        settings = storage.read(j, case / "sqlite.json")
        require(settings == sqlite_document(storage.SQLITE) and sha(settings) == terminal["sqlite_sha256"],
                "SQLite evidence differs")
        e = storage.Evidence(location, case / session, count)
        with location.checked(e.root):
            binding = e.read("binding.json", legacy.BINDING_LIMIT)
            require(sha(binding) == manifest["binding_sha256"], "reopen binding differs")
            model = sources.load(sources.LEARNER, sources.verify_sources()[1])
            state = f01.replay(e, model, session, binding, terminal["head"], count,
                               environment.EIGHT, terminal["checkpoint_sha256"])
            require(state.fingerprint() == terminal["model"], "reconstructed model differs")
            return state
