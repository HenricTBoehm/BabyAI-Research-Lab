"""Administrative state machine driver; no default clock or platform."""

from dataclasses import asdict

from .contract import (
    Admission, Clock, ClosureReceipt, Deadlines, Denied, OpenReceipt, Phase, Platform, Science,
)
from .ledger import Ledger, LedgerError, digest
from .state import State, valid_admission, valid_closure


class Backend:
    def __init__(self, ledger: Ledger, clock: Clock, platform: Platform):
        if clock is None or platform is None:
            raise Denied("explicit synthetic ports required")
        self.ledger = ledger
        self.clock = clock
        self.platform = platform
        prepared = ledger.writable and len(ledger.records) == 1
        observed_open = any(record["kind"] == "open" for record in ledger.records)
        if prepared:
            self.state = State()
        else:
            # Reopen cannot reconstruct a live writer acknowledgement. Old records
            # are historical evidence; they do not reopen the gate or confer PASS.
            science = Science.PENDING if observed_open else Science.BLOCKED
            for record in ledger.records:
                body = record["body"]
                if record["kind"] == "hold" or body.get("science") == Science.FAIL or (
                    record["kind"] == "stop" and body["receipt"]["reason"] != "normal"
                ):
                    science = Science.FAIL
            self.state = State(Phase.HOLD_UNRESOLVED, science)
        self.admission = None
        self.deadlines = None
        self.binding = None
        self.armed = False
        self.birth = None
        self.stop_verified = False
        self.trigger = None

    def _record(self, kind, **body):
        return self.ledger.append(kind, {"binding": self.binding, **body})

    def begin(self, admission: Admission) -> None:
        if not self.ledger.writable or self.state.phase != Phase.PREPARED:
            raise Denied("release interlock: no admission")
        if not valid_admission(admission) or not self.platform.authorized(admission):
            raise Denied("missing or mismatched administrative admission")
        deadlines = Deadlines(admission.t0)
        if not deadlines.t0 <= self.clock.now() < deadlines.fallback:
            raise Denied("admission outside external time window")

        self.admission = admission
        self.deadlines = deadlines
        self.state = self.state.begun()
        domain = admission.domain
        body = {"admission": asdict(admission), "fallback": deadlines.fallback,
                "total": deadlines.total}
        self.binding = digest(body)
        try:
            self.platform.arm(domain, deadlines)
            self.armed = True
        except (Denied, OSError):
            self.state = self.state.hold()
            self.ledger.writable = False
            raise
        try:
            opened = self.ledger.append("open", body)
            if self.platform.stage_held(domain) != domain:
                raise Denied("staged domain differs from reservation")
            birth = self.platform.start_once(domain, OpenReceipt(self.binding, opened))
            if birth.domain != domain or birth.supervisor.member not in domain.objects or not birth.streams:
                raise Denied("birth evidence differs from reservation")
            self.birth = birth
            self._record("started", at=self.clock.now(), birth=asdict(birth))
        except LedgerError:
            self._persistence_failed()
            raise
        except (Denied, OSError):
            self.fail()
            raise

    def _persistence_failed(self):
        # Independent platform gate/dispatch first; no additional ledger writes.
        self.state = self.state.hold()
        if self.armed:
            try:
                self.platform.stop(self.admission.domain, "persistence")
            except (Denied, OSError):
                pass  # The armed deadline still belongs to the platform.

    def _hold(self, reason):
        if self.state.phase != Phase.HOLD_UNRESOLVED:
            self.state = self.state.hold()
            self._record("hold", reason=reason, at=self.clock.now())

    def _apply_stop(self, stop):
        if stop == self.state.stop:
            return
        valid = (
            stop.domain == self.admission.domain and stop.gate_locked is True
            and self.deadlines.t0 <= stop.trigger <= self.clock.now()
            and (self.trigger is None or stop.trigger <= self.trigger)
            and (
                (stop.reason == "normal" and stop.dispatch is None and stop.acknowledged is None)
                or (stop.reason != "normal" and stop.dispatch is not None
                    and stop.acknowledged is not None
                    and stop.trigger <= stop.dispatch <= stop.acknowledged <= self.clock.now())
            )
        )
        already_held = self.state.phase == Phase.HOLD_UNRESOLVED
        self.stop_verified = valid
        if valid:
            self.trigger = stop.trigger
        self.state = self.state.stopped(stop)
        cleanup = self.deadlines.cleanup(stop.trigger) if valid else None
        self._record("stop", receipt=asdict(stop), cleanup=cleanup, verified=valid)
        if not valid:
            self._hold("unverified stop")
        elif already_held:
            self.state = self.state.hold()
        else:
            self.state = self.state.cleanup()

    def poll(self) -> None:
        if not self.armed or not self.ledger.writable or self.state.confirmed_at is not None:
            return
        try:
            stop = self.platform.stop_status(self.admission.domain)
            if stop is not None:
                self._apply_stop(stop)
            elif self.clock.now() >= self.deadlines.fallback:
                self.fail()
            trigger = self.trigger if self.trigger is not None else self.deadlines.fallback
            if self.clock.now() >= self.deadlines.cleanup(trigger):
                self._hold("closure deadline elapsed")
        except LedgerError:
            self._persistence_failed()
            raise
        except (Denied, OSError):
            self.fail()

    def _stop(self, reason):
        if not self.ledger.writable or self.admission is None or self.state.confirmed_at is not None:
            raise Denied("no active writable session")
        try:
            if self.armed:
                self._apply_stop(self.platform.stop(self.admission.domain, reason))
            else:
                self._hold("independent arming unavailable")
        except LedgerError:
            self._persistence_failed()
            raise
        except (Denied, OSError):
            try:
                self._hold("bound stop unavailable")
            except LedgerError:
                self._persistence_failed()
                raise

    def fail(self) -> None:
        self._stop("fault")

    def finish(self) -> bool:
        """One explicit closure attempt; a later incident observation cannot heal FAIL."""
        self.poll()
        if not self.ledger.writable or not self.armed or self.state.confirmed_at is not None:
            raise Denied("no open closure attempt")
        if self.state.phase == Phase.RUNNING:
            self._stop("normal")
        stop = self.state.stop
        if not self.stop_verified or self.birth is None:
            return False
        try:
            domain = self.admission.domain
            proof = self.platform.observe(domain)
            if not valid_closure(proof, self.admission, self.birth, stop, self.clock.now()):
                self.fail()
                self._hold("inadmissible closure evidence")
                return False
            candidate = self._record("candidate", closure=asdict(proof))
            confirmed = self.clock.now()  # after file and directory sync
            # A platform deadline or failure can occur while the writer is occupied.
            latest = self.platform.stop_status(domain)
            if latest != stop:
                self._hold("stop changed during evidence sync")
                return False
            closed = self.state.closed(proof, confirmed, self.deadlines)
            decision = self._record("closed", candidate=candidate, confirmed=confirmed,
                                    late=closed.late, science=closed.science)
            if not closed.late and self.clock.now() >= self.deadlines.cleanup(stop.trigger):
                self._hold("closure decision acknowledgement elapsed")
                return False
            if self.platform.stop_status(domain) != stop:
                self._hold("stop changed during decision sync")
                return False
            try:
                # The platform independently rechecks the original object and the gate.
                self.platform.release(domain, ClosureReceipt(self.binding, decision, confirmed))
            except (Denied, OSError):
                self._hold("retention release not verified")
                return False
            self.state = closed
            return True
        except LedgerError:
            self._persistence_failed()
            raise
        except (Denied, OSError):
            if self.state.confirmed_at is None:
                self.fail()
            try:
                self._hold("observation or retention release failed")
            except LedgerError:
                self._persistence_failed()
                raise
            return False
