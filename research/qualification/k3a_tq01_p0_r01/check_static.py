"""Verify the documented property surface from installed man pages, without a bus."""

import gzip
import re
from pathlib import Path

from .systemd import COMMON, SERVICE_PROPERTIES


MAN5 = Path("/usr/share/man/man5")
CONVERSION = {
    "Delegate": ("Delegate", "b"),
    "ExecStart": ("ExecStart", "a(sasbttttuii)"),
}
METHODS = {
    "GetUnit": ("in s", "out o"),
    "StartTransientUnit": ("in s", "in s", "in a(sv)", "in a(sa(sv))", "out o"),
    "StopUnit": ("in s", "in s", "out o"),
    "KillUnit": ("in s", "in s", "in i"),
    "CancelJob": ("in u",),
    "RefUnit": ("in s",),
    "UnrefUnit": ("in s",),
}


def man(name):
    with gzip.open(MAN5 / f"{name}.5.gz", "rt", encoding="utf-8") as page:
        return page.read()


def section(page, interface):
    start = f"interface org.freedesktop.systemd1.{interface} {{"
    return page.split(start, 1)[1].split("\n  };", 1)[0]


def require(condition, label):
    if not condition:
        raise SystemExit(f"unconfirmed installed systemd documentation: {label}")


def main():
    page = man("org.freedesktop.systemd1").replace(r"\&", "")
    manager = section(page, "Manager")
    for name, signature in METHODS.items():
        match = re.search(rf"^\s+{name}\((.*?)\);", manager, re.M | re.S)
        require(match is not None, name)
        args = tuple(" ".join(arg.split()[:-1]) for arg in match[1].split(","))
        require(args == signature, name)
    unit, service, slice_unit = (section(page, part) for part in ("Unit", "Service", "Slice"))
    properties = ((unit, "Id", "s"), (unit, "InvocationID", "ay"),
                  (slice_unit, "ControlGroup", "s"), (service, "ControlGroup", "s"),
                  (service, "MainPID", "u"), (service, "DelegateControllers", "as"),
                  (service, "Slice", "s"))
    for key, signature, _ in COMMON + SERVICE_PROPERTIES:
        key, signature = CONVERSION.get(key, (key, signature))
        target = unit if key == "CollectMode" else service
        properties += ((target, key, signature),)
        if key in ("TasksMax", "TasksAccounting"):
            properties += ((slice_unit, key, signature),)
    for target, key, signature in properties:
        require(re.search(rf"readonly {re.escape(signature)} {key}\s*=", target), key)

    directives = {
        "systemd.unit": ("CollectMode",),
        "systemd.resource-control": ("TasksAccounting", "TasksMax", "Delegate", "DelegateSubgroup"),
        "systemd.service": ("Type", "ExitType", "ExecStart", "Restart", "RuntimeMaxSec",
                            "RuntimeRandomizedExtraSec", "TimeoutStartSec", "TimeoutStopSec",
                            "TimeoutAbortSec", "TimeoutStartFailureMode", "TimeoutStopFailureMode",
                            "WatchdogSec"),
        "systemd.kill": ("KillMode", "KillSignal", "FinalKillSignal", "SendSIGKILL"),
        "systemd.exec": ("LimitAS", "LimitCORE", "LimitFSIZE", "UMask", "NoNewPrivileges",
                         "PrivateNetwork", "StandardInput", "StandardOutput", "StandardError"),
    }
    for name, keys in directives.items():
        text = man(name)
        for key in keys:
            require(r"\fI" + key + "=" in text, key)
    print(f"local manuals: {len(METHODS)} method signatures, {len(properties)} readback declarations, "
          f"{sum(map(len, directives.values()))} directives; no system bus")


if __name__ == "__main__":
    main()
