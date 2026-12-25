"""Use the unmodified F01 controller and substitute its one byte endpoint."""

import time

from ..exp01_mdp01_f01 import communication as wire
from ..exp01_mdp01_f01 import controller as f01
from ..exp01_mdp01_f01 import environment, persistence
from ..exp01_mdp01_f01.sources import Hold, require
from . import contract

launch = f01.launch
resume = f01.resume


class ProcessEndpoint:
    def __init__(self, controller, sandbox, deadline):
        self.controller, self.sandbox, self.deadline = controller, sandbox, deadline
        self.sequence = 0
        self.pending = None
        self.closed = False

    def exchange(self, raw):
        try:
            c = self.controller
            state, model = c.state, c.model
            req = wire.decode(raw)
            seq = self.sequence
            require(not self.closed and seq < 2 * contract.STEPS and c._busy
                    and c.status == "ACTIVE", "endpoint held, inactive or exhausted")
            body = req["body"]
            require(seq // 2 == state.steps
                    and raw == wire.request(model, state, seq, model.encode(body)),
                    "request sequence or model envelope mismatch")
            if seq % 2:
                self._authorize_update(body)
            else:
                require(self.pending is None and body["kind"] == "PROPOSE", "proposal phase")
            bootstrap = contract.pack(wire, model, state, raw)
            self.sequence += 1
            deadline = min(self.deadline, c.supervision.exchange_deadline() / 1e9)
            result = self.sandbox.run(bootstrap, mode="exchange", deadline=deadline,
                                      verify=lambda reply: wire.check_binding(raw, reply))
            self.pending = None if seq % 2 else (raw, result)
            return result
        except BaseException:
            self.close()
            raise

    def _authorize_update(self, body):
        # F01 already passed its single-use CommitGate. Recheck the actual
        # durable artefacts at the process boundary, before launching any update.
        c = self.controller
        e, s, j = c.evidence, c.state, c.journal
        ordinal = s.steps + 1
        require(self.pending is not None, "missing prior proposal")
        request, response = self.pending
        proposal = wire.decode(response)["body"]
        require(body["kind"] == "COMMITTED-SYNTHETIC"
                and body["ordinal"] == ordinal and body["before"] == proposal["before"]
                and body["action"] == proposal["action"], "update not bound to prior proposal")
        intent = j.make_intent(c.manifest, ordinal, s.head, body["action"], body["before"])
        after = body["after"]
        _, head = j.make_record(intent, after)
        require(c.model.encode(body) == c.model.committed_frame(
            s, ordinal, intent.action, intent.before, after, intent.identity, head),
                "update intent/head mismatch")
        expected = persistence.document(persistence.intent_doc(
            c.binding, c.checkpoint_anchor, intent, request, response), persistence.INTENT_LIMIT)
        require(e.read(persistence.intent_name(ordinal), persistence.INTENT_LIMIT) == expected,
                "update lacks matching durable intent")
        records = e.audit(c.session, head, ordinal)
        require(records[-1] == j.receipt_for(intent, after, head), "update receipt mismatch")

    def close(self):
        self.closed = True


class Session(f01.SessionController):
    def __init__(self, parent, sandbox, *, steps, deadline):
        require(type(steps) is int and steps in (1, contract.STEPS)
                and time.monotonic() < deadline, "only fixed B/C qualification")
        self.limit, self.deadline = steps, deadline
        super().__init__(parent, environment.EIGHT)
        self._endpoint.close()  # Inert F01 endpoint; receives zero requests.
        self._endpoint = ProcessEndpoint(self, sandbox, deadline)
        self.channel = wire.Channel(self._endpoint, self.supervision)

    def _step(self, before):
        require(self.attempts <= self.limit and time.monotonic() < self.deadline, "F02 step bound")
        return super()._step(before)

    def finish(self):
        self._active()
        try:
            require(self.state.steps == self.limit and self._endpoint.sequence == 2 * self.limit
                    and not self._endpoint.closed and time.monotonic() < self.deadline,
                    "missing complete synthetic exchange series")
        except Hold:
            self._stop(False, "F02_INCOMPLETE")
            raise
        return super().finish()
