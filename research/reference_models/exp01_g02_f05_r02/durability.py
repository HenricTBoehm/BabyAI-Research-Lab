"""F03-B controller-only storage checks; Linux and a bound local ext4 mount."""
from contextlib import contextmanager
from pathlib import Path
import os
import stat
import tempfile
from typing import NamedTuple


class Hold(RuntimeError):
    pass


class Storage(NamedTuple):
    target: str
    root: str
    device: str
    source: str
    super_options: frozenset


class Mount(NamedTuple):
    id: str
    storage: Storage
    fstype: str
    options: frozenset


def require(ok, reason):
    if not ok:
        raise Hold(reason)


@contextmanager
def opened(path, *, at=None, directory=True):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK
    fd = os.open(path, flags | (os.O_DIRECTORY if directory else 0), dir_fd=at)
    try:
        yield fd
    finally:
        os.close(fd)


def mount_at(fd):
    def device(dev):
        return f"{os.major(dev)}:{os.minor(dev)}"

    fields = Path(f"/proc/self/fdinfo/{fd}").read_text().splitlines()
    ids = [line.split()[1] for line in fields if line.startswith("mnt_id:\t")]
    require(len(ids) == 1, "evidence mount ID unavailable")
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        left, right = line.split(" - ", 1)
        mount_id, _, dev, root, target, options, *_ = left.split()
        if mount_id == ids[0]:
            fstype, source, super_options = right.split()
            require(dev == device(os.fstat(fd).st_dev), "evidence device mismatch")
            return Mount(mount_id, Storage(target, root, dev, source,
                                           frozenset(super_options.split(","))),
                         fstype, frozenset(options.split(",")))
    raise Hold("evidence mount absent from mountinfo")


def qualified(fd, binding, *, outer=False):
    require(type(binding) is Storage, "no qualified evidence storage binding")
    mount = mount_at(fd)
    storage = mount.storage
    unsafe = {"nobarrier", "barrier=0", "noload", "norecovery", "data=writeback", "ro"}
    require(mount.fstype == "ext4" and "rw" in mount.options
            and "rw" in storage.super_options and not unsafe & storage.super_options,
            "evidence filesystem or sync options not permitted")
    if outer:
        require(storage.target == "/evidence" and storage[2:] == binding[2:],
                "outer evidence storage binding mismatch")
    else:
        require(storage == binding and storage.source.startswith("/dev/"),
                "host evidence storage binding mismatch")
        st = os.stat(storage.source)
        require(stat.S_ISBLK(st.st_mode) and st.st_rdev == os.fstat(fd).st_dev,
                "evidence source is not the bound block device")
    return mount


def private(fd, *, directory=True):
    st = os.fstat(fd)
    if directory:
        valid = stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode) == 0o700
    else:
        valid = (stat.S_ISREG(st.st_mode) and stat.S_IMODE(st.st_mode) == 0o600
                 and st.st_nlink == 1)
    require(valid and st.st_uid == os.getuid(), "evidence path is not private")


@contextmanager
def host_parent(path):
    """Resolve the fixed path without symlinks or untrusted writable ancestors."""
    require(path.is_absolute() and ".." not in path.parts, "invalid fixed evidence path")

    @contextmanager
    def descend(fd, parts):
        st = os.fstat(fd)
        require(st.st_uid in (0, os.getuid()) and not st.st_mode & 0o022,
                "untrusted evidence path ancestor")
        if not parts:
            private(fd)
            yield fd
        else:
            with opened(parts[0], at=fd) as child, descend(child, parts[1:]) as parent:
                yield parent

    with opened("/") as fd, descend(fd, path.parts[1:]) as parent:
        yield parent


def new_root(parent, binding, budget):
    require(type(binding) is Storage, "no qualified evidence storage binding")
    with host_parent(parent) as fd:
        mount = qualified(fd, binding)
        capacity = os.fstatvfs(fd)
        require(capacity.f_bavail * capacity.f_frsize >= budget and capacity.f_favail >= 128,
                "insufficient evidence capacity")
        os.fsync(fd)
        root = Path(tempfile.mkdtemp(prefix="exp-f05-r02-f03-b-evidence-", dir=parent))
        with opened(root.name, at=fd) as run_fd:
            private(run_fd)
            require(mount_at(run_fd) == mount, "run root not on qualified mount")
            os.fsync(run_fd)
        os.fsync(fd)
    return root


def host_data(root, binding):
    """Check and sync the directory links from the bound host parent to data."""
    with (host_parent(root.parent.parent) as parent,
          opened(root.parent.name, at=parent) as run_fd,
          opened(root.name, at=run_fd) as phase_fd,
          opened("data", at=phase_fd) as data_fd):
        mount = qualified(parent, binding)
        for fd in (data_fd, phase_fd, run_fd):
            private(fd)
            require(mount_at(fd) == mount, "phase evidence not on qualified mount")
            os.fsync(fd)
        os.fsync(parent)


def outer_mount(root, binding):
    with opened(root) as fd:
        private(fd)
        return qualified(fd, binding, outer=True)


def sync_commit(root, binding, mount, journal, ordinal):
    """Require successful sync of the committed DB, exact receipt and their links."""
    with opened(root) as evidence:
        private(evidence)
        require(qualified(evidence, binding, outer=True) == mount,
                "outer evidence mount changed")
        with (opened("journal", at=evidence) as directory,
              opened(journal.RECEIPTS, at=directory) as receipts,
              opened(journal.DB, at=directory, directory=False) as database,
              opened(f"{ordinal:04d}.json", at=receipts, directory=False) as receipt):
            for fd in (directory, receipts):
                private(fd)
            for fd in (database, receipt):
                private(fd, directory=False)
            for fd in (database, receipt, receipts, directory, evidence):
                require(mount_at(fd) == mount, "commit evidence not on qualified mount")
                os.fsync(fd)
