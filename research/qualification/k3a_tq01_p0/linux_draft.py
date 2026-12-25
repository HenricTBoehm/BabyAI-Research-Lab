"""Unwired Linux/systemd boundary. No activation switch, transport or syscall."""

from .contract import Denied


def _inactive(*args, **kwargs):
    raise Denied("P0: operative Linux/systemd activation denied")


class LinuxSystemdDraft:
    """Reserved contract slots for the bound manager/observer/writer build.

    arm/start_once: BOOTTIME absolute timer and generation-bound clone gate
    in PID 1; stage_held: actual prune hold, not RefUnit alone.
    stop: lock gate, then bound Slice cgroup.kill (no sync D-Bus roundtrip);
    stop_status/observe: manager/reaper export plus held-FD identity readbacks.
    release: after correlated ledger sync and gate readback.
    """

    authorized = arm = stage_held = start_once = _inactive
    stop_status = stop = observe = release = _inactive


if __name__ == "__main__":
    raise SystemExit("P0: operative Linux/systemd activation denied")
