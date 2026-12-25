"""EXP-01-MDP01-F01 v0.1.0: single-use, synthetic development controller."""

import os
from pathlib import Path
import re
import threading
import time
import uuid

from . import communication as wire
from . import environment as env
from . import persistence as storage
from .sources import DURABILITY, JOURNAL, LEARNER, Hold, load, require, sha, verify_sources
from .supervision import CLEANUP, TOTAL, WORK, Supervision


def launch(*args, **kwargs):
    raise Hold("EXP-G03 NOT AUTHORIZED: operational learner/environment start disabled")


def resume(*args, **kwargs):
    raise Hold("no automatic or manual reopening of a synthetic writer")


def session_identity():
    # Identity only. Never used as a seed or delivered as fixture information.
    return "EXP-F02-SYNTHETIC-MDP01-" + uuid.uuid4().hex.upper()


def proposal_frames(model, state, before):
    raw = model.proposal_frame(state, before)
    _, reply = model.handle(state, raw)
    req = wire.request(model, state, 2 * state.steps, raw)
    return req, wire.response(model, state, req, reply)


def update_frames(model, state, intent, after, head):
    raw = model.committed_frame(state, intent.ordinal, intent.action, intent.before,
                                after, intent.identity, head)
    updated, reply = model.handle(state, raw)
    req = wire.request(model, state, 2 * state.steps + 1, raw)
    return updated, req, wire.response(model, updated, req, reply)


def replay(e, model, session, binding_raw, head, count, vector, checkpoint_anchor):
    """Reconstruct a complete anchored synthetic prefix, read-only from fresh FDs."""
    j = e.journal
    require(type(count) is int and 0 <= count <= wire.STEPS and count <= len(vector),
            "replay count out of bounds")
    require(e.read("binding.json", storage.BINDING_LIMIT) == binding_raw, "run binding mismatch")
    binding = sha(binding_raw)
    records = e.audit(session, head, count)
    m = j.manifest(session)
    state = model.initial(j.digest(m), j.genesis(m))
    previous = binding
    expected_names = {"binding.json", "journal"}
    for ordinal, record in enumerate(records, 1):
        before, after = vector[ordinal - 1]
        req, reply = proposal_frames(model, state, before)
        i = j.make_intent(m, ordinal, state.head, wire.decode(reply)["body"]["action"], before)
        _, expected_head = j.make_record(i, after)
        require(record == j.receipt_for(i, after, expected_head), "synthetic replay record mismatch")
        intent_raw = storage.document(storage.intent_doc(binding, previous, i, req, reply),
                                      storage.INTENT_LIMIT)
        intent_name, checkpoint_name = storage.intent_name(ordinal), storage.checkpoint_name(ordinal)
        require(e.read(intent_name, storage.INTENT_LIMIT) == intent_raw, "replay intent mismatch")
        state, req, reply = update_frames(model, state, i, after, record.head)
        checkpoint_raw = storage.document(storage.checkpoint_doc(binding, intent_raw, state.head,
                                                                 req, reply),
                                          storage.CHECKPOINT_LIMIT)
        require(e.read(checkpoint_name, storage.CHECKPOINT_LIMIT) == checkpoint_raw,
                "replay checkpoint mismatch")
        previous = sha(checkpoint_raw)
        expected_names.update((intent_name, checkpoint_name))
    names = {path.name for path in e.root.iterdir()}
    require(names - {"closure.json"} == expected_names, "unexpected or partial replay artifact")
    require(state.head == head and previous == checkpoint_anchor, "replay anchor mismatch")
    return state


class SessionController:
    """Trusted serial controller. The endpoint only sees the F01 byte protocol."""

    def __init__(self, parent, vector, *, session=None, clock=time.monotonic_ns):
        self.supervision = Supervision(clock)  # Before any run-bound writes or endpoint creation.
        self.status = "STARTING"
        self.attempts = 0
        self._owner = (os.getpid(), threading.get_ident())
        self._busy = False
        self._writer = self._endpoint = None
        self.environment = env.FixedEnvironment(vector)
        self._vector = vector
        self.session = session_identity() if session is None else session
        require(type(self.session) is str
                and re.fullmatch(r"EXP-F02-SYNTHETIC-MDP01-[0-9A-F]{32}", self.session),
                "invalid MDP01 synthetic identity")
        self.source_hash, files = verify_sources()
        self.model = load(LEARNER, files)
        self.journal = load(JOURNAL, files)
        durability = load(DURABILITY, files)
        self.manifest = self.journal.manifest(self.session)
        self.state = self.model.initial(self.journal.digest(self.manifest),
                                        self.journal.genesis(self.manifest))
        self.binding_raw = storage.document({
            "version": storage.VERSION, "session": self.session, "seed": None,
            "mode": "FIXED-SYNTHETIC", "source_manifest_sha256": self.source_hash,
            "fixture_sha256": sha(wire.canonical(vector)), "wire": wire.VERSION,
            "policy": self.model.POLICY, "genesis_head": self.state.head,
            "genesis_model_sha256": self.state.fingerprint(), "max_attempts": wire.STEPS,
            "t0_ns": self.supervision.t0, "work_ns": WORK, "cleanup_ns": CLEANUP, "total_ns": TOTAL,
        }, storage.BINDING_LIMIT)
        self.binding = self.checkpoint_anchor = sha(self.binding_raw)
        self.evidence = storage.Evidence(self.journal, durability, Path(parent).absolute() / self.session)
        self.journal.private_dir(self.evidence.root.parent)
        self.supervision.work()
        self.evidence.root.mkdir(mode=0o700)  # Existing identity: never touch its evidence.
        try:
            self._writer = self.evidence.initialize(self.session, self.binding_raw)
            self.supervision.work()
            self._endpoint = wire.SyntheticLearner(self.model, self.state.manifest, self.state.head)
            self.channel = wire.Channel(self._endpoint, self.supervision)
            self.status = "ACTIVE"
        except BaseException:
            self._stop(False, "START_FAILURE")
            raise

    def _active(self):
        require((os.getpid(), threading.get_ident()) == self._owner, "foreign controller owner")
        require(self.status == "ACTIVE" and not self._busy, "session held, closed or busy")

    def _check_current(self):
        e, s = self.evidence, self.state
        self.model.validate_state(s)
        require(e.read("binding.json", storage.BINDING_LIMIT) == self.binding_raw,
                "session binding changed")
        e.audit(self.session, s.head, s.steps)
        if s.steps:
            raw = e.read(storage.checkpoint_name(s.steps), storage.CHECKPOINT_LIMIT)
            require(sha(raw) == self.checkpoint_anchor and s.fingerprint() == self._accepted_model,
                    "current checkpoint or model changed")
        else:
            require(s == self.model.initial(self.journal.digest(self.manifest),
                                            self.journal.genesis(self.manifest)), "genesis model changed")

    def step(self, before):
        self._active()
        self._busy = True
        try:
            self.supervision.work()
            require(self.attempts < wire.STEPS, "step ceiling")
            self.attempts += 1
            return self._step(before)
        except BaseException:
            self._stop(False, "STEP_FAILURE")
            raise
        finally:
            self._busy = False

    def _step(self, before):
        m, s, e = self.model, self.state, self.evidence
        ordinal = self.attempts
        env.observation(before)
        require(before == self.environment.before(ordinal), "unexpected public observation")
        self._check_current()
        req, expected = proposal_frames(m, s, before)
        reply = self.channel.exchange(req)
        action = wire.decode(reply)["body"].get("action")
        env.action(action)
        require(reply == expected, "proposal differs from the exact reference")
        self.supervision.work()
        i = self._writer.prepare(action, before)
        intent_raw = storage.document(storage.intent_doc(self.binding, self.checkpoint_anchor,
                                                         i, req, reply), storage.INTENT_LIMIT)
        name = storage.intent_name(ordinal)
        e.write(name, intent_raw, storage.INTENT_LIMIT)
        require(e.read(name, storage.INTENT_LIMIT) == intent_raw, "intent readback mismatch")
        self.supervision.work()
        after = self.environment.take(ordinal, before, action)
        self.supervision.work()
        self._writer.confirm(i, after)
        e.sync_commit(ordinal)
        head = storage.CommitGate(e, self.session, i, intent_raw).authorize(after)
        self.supervision.work()
        updated, req, expected = update_frames(m, s, i, after, head)
        reply = self.channel.exchange(req)
        require(reply == expected, "update or full model differs from the exact reference")
        e.audit(self.session, head, ordinal)
        self.supervision.work()
        checkpoint_raw = storage.document(storage.checkpoint_doc(self.binding, intent_raw, head,
                                                                 req, reply),
                                          storage.CHECKPOINT_LIMIT)
        e.publish(ordinal, checkpoint_raw)
        e.audit(self.session, head, ordinal)
        self.supervision.work()
        self.state, self.checkpoint_anchor = updated, sha(checkpoint_raw)
        self._accepted_model = updated.fingerprint()
        return updated

    def finish(self):
        self._active()
        self._busy = True
        try:
            self.supervision.work()
            require(self.state.steps > 0, "qualification requires a complete step")
            self._endpoint.close()
            self._writer.close()
            require(verify_sources()[0] == self.source_hash, "source binding changed during test")
            reconstructed = replay(self.evidence, self.model, self.session, self.binding_raw,
                                   self.state.head, self.state.steps, self._vector,
                                   self.checkpoint_anchor)
            require(reconstructed == self.state, "final model reconstruction mismatch")
            self.supervision.work()
        except BaseException:
            self._stop(False, "FINISH_FAILURE")
            raise
        finally:
            self._busy = False
        self._stop(True, "FINISHED")
        require(self.status == "COMPLETE", "synthetic closure not confirmed")
        return reconstructed

    def interrupt(self):
        self._active()
        self._stop(False, "INTERRUPTED")

    def _stop(self, success, reason):
        # Latch HOLD before any clock, stop, writer close or evidence operation can fail.
        self.status = "HOLD"
        deadline = observed = stop_time = None
        closed = True
        try:
            deadline = self.supervision.begin_stop()
        except Exception:
            closed = False
        try:
            observed = self.supervision.group.stop()
        except Exception:
            closed = False
        for component in (self._endpoint, self._writer):
            try:
                if component is not None:
                    component.close()
            except Exception:
                closed = False
        try:
            stop_time = self.supervision.now()
        except Exception:
            closed = False
        complete = (closed and observed is not None and observed.complete()
                    and stop_time < deadline)
        raw = storage.document({
            "kind": "SIMULATED-CLOSURE", "binding": self.binding, "reason": reason,
            "stop_ns": stop_time, "cleanup_deadline_ns": deadline,
            "stop": observed.stopped if observed else None, "eof": observed.eof if observed else None,
            "reaped": observed.reaped if observed else None, "empty": observed.empty if observed else None,
            "timely_simulated_cleanup": complete, "attempts": self.attempts,
            "accepted_steps": self.state.steps,
            "head": self.state.head, "checkpoint_sha256": self.checkpoint_anchor,
            "exchanges": self.channel.exchanges if hasattr(self, "channel") else 0,
            "wire_bytes": self.channel.bytes if hasattr(self, "channel") else 0,
        }, storage.CLOSURE_LIMIT)
        self.evidence.write("closure.json", raw, storage.CLOSURE_LIMIT)
        require(self.evidence.read("closure.json", storage.CLOSURE_LIMIT) == raw,
                "closure readback mismatch")
        if success and complete and self.supervision.now() < deadline:
            self.status = "COMPLETE"
