"""Typed systemd 257 requests. The manager-side gate is not a D-Bus method."""

import re
from dataclasses import dataclass

from ..k3a_tq01_p0.contract import Denied


MANAGER = "org.freedesktop.systemd1.Manager"
UNIT = "org.freedesktop.systemd1.Unit"
SERVICE = "org.freedesktop.systemd1.Service"
DBUS_PROPERTIES = "org.freedesktop.DBus.Properties"
ROOT = "/org/freedesktop/systemd1"
SUPERVISOR = "/usr/libexec/k3a-tq01/supervisor"

COMMON = (
    ("TasksAccounting", "b", True), ("TasksMax", "t", 4), ("CollectMode", "s", "inactive"),
)
SERVICE_PROPERTIES = (
    ("Type", "s", "exec"), ("ExitType", "s", "main"), ("Restart", "s", "no"),
    # Delegate= takes a controller array on assignment; DelegateControllers is readback.
    ("Delegate", "as", ("pids",)), ("DelegateSubgroup", "s", "supervisor"),
    ("ExecStart", "a(sasb)", ((SUPERVISOR, (SUPERVISOR,), False),)),
    ("RuntimeMaxUSec", "t", 9_000_000), ("RuntimeRandomizedExtraUSec", "t", 0),
    ("TimeoutStartUSec", "t", 3_000_000), ("TimeoutStopUSec", "t", 1_000_000),
    ("TimeoutAbortUSec", "t", 1_000_000), ("TimeoutStartFailureMode", "s", "kill"),
    ("TimeoutStopFailureMode", "s", "kill"), ("WatchdogUSec", "t", 0),
    ("KillMode", "s", "control-group"), ("KillSignal", "i", 15),
    ("FinalKillSignal", "i", 9), ("SendSIGKILL", "b", True),
    ("LimitAS", "t", 134_217_728), ("LimitASSoft", "t", 134_217_728),
    ("LimitCORE", "t", 0), ("LimitCORESoft", "t", 0),
    ("LimitFSIZE", "t", 262_144), ("LimitFSIZESoft", "t", 262_144),
    ("UMask", "u", 0o077), ("NoNewPrivileges", "b", True), ("PrivateNetwork", "b", True),
    ("StandardInput", "s", "null"), ("StandardOutput", "s", "null"),
    ("StandardError", "s", "null"),
)
LEAVES = ("supervisor", "work", "work/control", "work/fixture")
TASK_LIMITS = (4, 4, 1, 3, 1, 2)


def validate_domain(domain):
    run = domain.session.run
    if not re.fullmatch(r"[a-f0-9]{32}", run) or not re.fullmatch(r"[a-f0-9]{32}", domain.invocation):
        raise Denied("invalid run or invocation ID")
    if int(domain.invocation, 16) == 0:
        raise Denied("null invocation ID")
    stem = "k3atq" + run
    slice_unit, service = stem + ".slice", stem + ".service"
    slice_path = "/" + slice_unit
    service_path = slice_path + "/" + service
    paths = (slice_path, service_path) + tuple(service_path + "/" + leaf for leaf in LEAVES)
    if ((domain.slice_unit, domain.service_unit) != (slice_unit, service)
            or tuple(group.path for group in domain.objects) != paths):
        raise Denied("non-exclusive unit or cgroup layout")


@dataclass(frozen=True)
class Call:
    path: str
    interface: str
    method: str
    signature: str
    args: tuple
    result: str


def manager(method, signature, args, result):
    return Call(ROOT, MANAGER, method, signature, args, result)


def transient(domain):
    """Data for a fenced manager implementation, not a stand-alone launcher.

    The ExecStart pathname is descriptive of the provisioned entry point;
    execution by pathname alone cannot satisfy the pinned-FD start contract.
    """
    validate_domain(domain)
    props = COMMON + (("Slice", "s", domain.slice_unit),) + SERVICE_PROPERTIES
    sig = "ssa(sv)a(sa(sv))"
    def pack(values):
        return tuple((key, (kind, value)) for key, kind, value in values)

    return (
        manager("StartTransientUnit", sig, (domain.slice_unit, "fail", pack(COMMON), ()), "o"),
        manager("StartTransientUnit", sig, (domain.service_unit, "fail", pack(props), ()), "o"),
    )


def maintenance(domain, job_id):
    """Exact bound administrative requests for a future fenced cleanup path."""
    validate_domain(domain)
    if type(job_id) is not int or not 0 < job_id < 2**32:
        raise Denied("invalid job ID")
    return (
        manager("CancelJob", "u", (job_id,), ""),
        manager("StopUnit", "ss", (domain.service_unit, "fail"), "o"),
        manager("StopUnit", "ss", (domain.slice_unit, "fail"), "o"),
        manager("KillUnit", "ssi", (domain.service_unit, "all", 9), ""),
        manager("RefUnit", "s", (domain.service_unit,), ""),
        manager("UnrefUnit", "s", (domain.service_unit,), ""),
    )


class Readback:
    """Injected typed exchange pinned to one authenticated manager peer."""

    def __init__(self, exchange):
        self.exchange = exchange

    def _reply(self, call):
        reply = self.exchange(call)
        if not isinstance(reply, tuple) or len(reply) != 2:
            raise Denied("missing D-Bus reply envelope")
        signature, args = reply
        if signature != call.result or type(args) is not tuple or len(args) != 1:
            raise Denied("incomplete or unexpected D-Bus reply")
        return args[0]

    def _property(self, path, interface, name, signature):
        variant = self._reply(Call(path, DBUS_PROPERTIES, "Get", "ss", (interface, name), "v"))
        if not isinstance(variant, tuple) or len(variant) != 2 or variant[0] != signature:
            raise Denied("unexpected D-Bus property type")
        return variant[1]

    def verify(self, domain):
        validate_domain(domain)
        for unit, group, interface in (
            (domain.slice_unit, domain.objects[0], "org.freedesktop.systemd1.Slice"),
            (domain.service_unit, domain.objects[1], SERVICE),
        ):
            path = self._reply(manager("GetUnit", "s", (unit,), "o"))
            if not isinstance(path, str) or not re.fullmatch(ROOT + r"/unit/[a-zA-Z0-9_]+", path):
                raise Denied("invalid Unit object path")
            if (self._property(path, UNIT, "Id", "s") != unit
                    or self._property(path, interface, "ControlGroup", "s") != group.path):
                raise Denied("different Unit or ControlGroup")
            if interface == SERVICE and self._property(path, UNIT, "InvocationID", "ay") != bytes.fromhex(domain.invocation):
                raise Denied("different service invocation")
