"""Pure lifecycle rules and closure validation."""

from dataclasses import dataclass, replace
import re

from .contract import Admission, Birth, Cgroup, Closure, Deadlines, Domain, Phase, Science, Session, Stop


def sha256_text(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None


def valid_admission(admission: Admission) -> bool:
    if not isinstance(admission, Admission) or not isinstance(admission.domain, Domain):
        return False
    domain = admission.domain
    groups = domain.objects
    if (not isinstance(domain.session, Session) or not isinstance(groups, tuple)
            or not all(isinstance(group, Cgroup) for group in groups)):
        return False
    labels = (
        admission.owner_decision, admission.token, domain.session.target,
        domain.session.boot, domain.session.run, domain.generation, domain.slice_unit,
        domain.service_unit, domain.invocation,
    )
    return (
        all(isinstance(label, str) and 0 < len(label) <= 128 for label in labels)
        and sha256_text(admission.source_sha256) and sha256_text(admission.candidate_sha256)
        and type(admission.t0) is int and admission.t0 >= 0
        and 2 <= len(groups) <= 8 and domain.slice_unit != domain.service_unit
        and all(
            isinstance(group.path, str) and 1 < len(group.path) <= 256
            and all(type(value) is int and value > 0
                    for value in (group.mount, group.device, group.inode))
            and all(isinstance(ref, str) and 0 < len(ref) <= 128
                    for ref in (group.directory_ref, group.events_ref))
            for group in groups
        )
        and len({group.path for group in groups}) == len(groups)
        and len({(group.mount, group.device, group.inode) for group in groups}) == len(groups)
        and len({ref for group in groups for ref in (group.directory_ref, group.events_ref)})
        == 2 * len(groups)
        and all(
            group.path.startswith("/") and ".." not in group.path.split("/")
            and group.mount == groups[0].mount and group.device == groups[0].device
            for group in groups
        )
        and all(group.path.startswith(groups[0].path + "/") for group in groups[1:])
    )


def valid_closure(proof: Closure, admission: Admission, birth: Birth, stop: Stop, now: int) -> bool:
    domain = admission.domain
    processes = set(proof.inventory)
    return (
        proof.before == proof.after == domain
        and proof.gate_locked is True and proof.retained is True
        and (stop.acknowledged if stop.acknowledged is not None else stop.trigger)
        <= proof.observed <= now
        and tuple(probe.before for probe in proof.populations) == domain.objects
        and all(probe.before == probe.after and probe.populated is False
                for probe in proof.populations)
        and len(processes) == len(proof.inventory)
        and birth.supervisor in processes and set(birth.streams) <= set(proof.streams)
        and len({(process.pid, process.start) for process in processes}) == len(processes)
        and len({process.pidfd_ref for process in processes}) == len(processes)
        and all(process.pid > 0 and process.start >= 0 and process.pidfd_ref
                and process.member in domain.objects for process in processes)
        and len(proof.exits) == len(processes)
        and {event.process for event in proof.exits} == processes
        and all(event.exited is True and event.reaped is True
                and event.wait_status is not None and event.reaper_ref for event in proof.exits)
        and len(set(proof.streams)) == len(proof.streams)
        and len(set(proof.eof)) == len(proof.eof)
        and set(proof.eof) == set(proof.streams)
    )


@dataclass(frozen=True)
class State:
    phase: Phase = Phase.PREPARED
    science: Science = Science.BLOCKED
    stop: Stop | None = None
    confirmed_at: int | None = None
    late: bool = False

    def begun(self) -> "State":
        return State(Phase.RUNNING, Science.PENDING)

    def stopped(self, stop: Stop) -> "State":
        science = self.science if stop.reason == "normal" else Science.FAIL
        return replace(self, phase=Phase.STOP_REQUESTED, science=science, stop=stop)

    def cleanup(self) -> "State":
        phase = Phase.CLEANUP_PENDING
        if self.phase == Phase.HOLD_UNRESOLVED:
            phase = Phase.HOLD_UNRESOLVED
        return replace(self, phase=phase)

    def hold(self) -> "State":
        science = Science.FAIL if self.science != Science.BLOCKED else Science.BLOCKED
        return replace(self, phase=Phase.HOLD_UNRESOLVED, science=science)

    def closed(self, proof: Closure, confirmed: int, deadlines: Deadlines) -> "State":
        late = confirmed >= deadlines.cleanup(self.stop.trigger)
        passed = (
            self.science == Science.PENDING and not late
            and proof.science_ok is True and sha256_text(proof.science_sha256)
            and bool(proof.inventory) and bool(proof.streams)
        )
        return replace(self, phase=Phase.CLOSED_VERIFIED, confirmed_at=confirmed,
                       late=late, science=Science.PASS if passed else Science.FAIL)
