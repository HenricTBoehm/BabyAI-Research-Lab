"""Admission and reservations for the fixed, trusted MDP01 development paths."""

from dataclasses import dataclass
import resource
import time

from ..exp01_mdp01_f01 import communication as wire, persistence as legacy
from ..exp01_mdp01_f01.sources import require
from ..exp01_mdp01_f02 import linux, transport
from ..exp01_mdp01_f03 import storage

MIB = 1024**2
WORK_MS, CLEANUP_MS = 120_000, 60_000
TASKS, HOST_AS, HOST_CPU = 8, 256 * MIB, 120
CONTROL_BYTES = 4096
CLOSURE_BYTES = 8192
CONSOLE_BYTES = 12 * 1024
STAGE_FILES = 256
FILTER_BYTES = storage.FILE_LIMIT  # inherited while creating the anonymous file
CANARY_BYTES = len(linux.CANARY)
# The additional byte on each output pipe detects overflow; it is not accepted.
TRANSPORT_BYTES = 2 * transport.FRAME_BYTES + transport.REPORT_BYTES + transport.STDERR_BYTES + 2


@dataclass(frozen=True)
class Lease:
    t0: int
    work_ms: int = WORK_MS
    cleanup_ms: int = CLEANUP_MS
    nonce: str = ""

    @property
    def work_end(self):
        return self.t0 + self.work_ms

    @property
    def total_end(self):
        return self.work_end + self.cleanup_ms

    def work(self):
        now = time.clock_gettime_ns(time.CLOCK_BOOTTIME) // 1_000_000
        require(self.t0 <= now < self.work_end, "F04 work deadline")
        return now

    def monotonic_deadline(self):
        # Convert the remaining BOOTTIME allowance for F02's MONOTONIC API.
        # Sample MONOTONIC first so preemption can only shorten the conversion.
        base = time.monotonic()
        return base + (self.work_end - self.work()) / 1000


class Admission:
    def __init__(self, lease, steps):
        require(type(steps) is int and 1 <= steps <= wire.STEPS, "F04 step profile")
        self.lease, self.steps = lease, steps
        self.attempts = self.starts = 0
        self.held = False

    def _check(self):
        require(not self.held, "F04 admission held")
        self.lease.work()

    def step(self):
        try:
            self._check()
            require(self.attempts < self.steps, "F04 step ceiling")
            self.attempts += 1
        except BaseException:
            self.held = True
            raise

    def launch(self, request):
        try:
            self._check()
            require(0 < len(request) <= transport.FRAME_BYTES, "F04 bootstrap bound")
            require(self.starts < 2 * self.steps and self.starts < 2 * self.attempts,
                    "F04 launcher slot exhausted")
            self.starts += 1
        except BaseException:
            self.held = True
            raise


def retained_limits(steps):
    # F03: fixed schema; one DB, one DELETE sidecar, one checkpoint scratch
    # name, one binding; each step has exactly one intent, receipt and checkpoint.
    # The F03 documents, F04 binding, audit, closure and F02 reports have separate slots.
    require(type(steps) is int and 1 <= steps <= wire.STEPS, "F04 evidence profile")
    byte_limit = (2 * storage.FILE_LIMIT + legacy.BINDING_LIMIT + legacy.CHECKPOINT_LIMIT
                  + 5 * storage.DOCUMENT + CLOSURE_BYTES
                  + steps * (legacy.INTENT_LIMIT + legacy.RECEIPT_LIMIT
                             + legacy.CHECKPOINT_LIMIT + 2 * storage.DOCUMENT))
    return byte_limit, 10 + 5 * steps


class EvidenceReservation:
    """Reserve non-overlapping worst-case slots before starting any writer."""

    def __init__(self, steps, *, bytes_available, files_available):
        retained, files = retained_limits(steps)
        self.peak_bytes = retained + linux.STAGING_BYTES + FILTER_BYTES + CANARY_BYTES
        self.peak_files = files + STAGE_FILES + 2
        require(bytes_available >= self.peak_bytes and files_available >= self.peak_files,
                "F04 evidence budget insufficient before creation")
        self.retained_bytes, self.retained_files = retained, files


def host_limits():
    for kind, maximum in ((resource.RLIMIT_AS, HOST_AS), (resource.RLIMIT_CPU, HOST_CPU),
                          (resource.RLIMIT_CORE, 0), (resource.RLIMIT_FSIZE, linux.STAGING_BYTES)):
        soft, hard = resource.getrlimit(kind)
        require(all(v == resource.RLIM_INFINITY or v >= maximum for v in (soft, hard)),
                "host limit below qualified profile")
        resource.setrlimit(kind, (maximum, maximum))
