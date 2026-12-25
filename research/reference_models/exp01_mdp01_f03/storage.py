"""MDP01-F03 v0.1.0: private, mount-bound storage for fixed synthetic cases."""

from contextlib import ExitStack, contextmanager
import os
from pathlib import Path
import pwd
import resource
import sqlite3
import stat
import uuid

from ..exp01_mdp01_f01 import persistence as f01, sources
from ..exp01_mdp01_f02 import linux

VERSION = "MDP01-F03-PERSISTENCE-v0.1.0"
DOCUMENT = 4096
FILE_LIMIT = f01.DB_LIMIT
STEP_LIMIT = 8
SESSION_BYTES = (2 * FILE_LIMIT + 3 * DOCUMENT + f01.BINDING_LIMIT
                 + STEP_LIMIT * (f01.INTENT_LIMIT + f01.CHECKPOINT_LIMIT + f01.RECEIPT_LIMIT)
                 + f01.CHECKPOINT_LIMIT)
# SBC-03: The locally qualified private path and device binding are not distributed.
PARENT_SUFFIX = None
PRIVATE_DEVICE = None
REQUIRED_BYTES = 64 * 1024 * 1024
REQUIRED_INODES = 1024
SQLITE = {"journal_mode": "delete", "synchronous": 3, "page_size": 4096,
          "max_page_count": FILE_LIMIT // 4096, "temp_store": 2,
          "locking_mode": "normal", "busy_timeout": 0, "trusted_schema": 0}
require = sources.require


def pinned():
    here = Path(__file__).resolve().parent
    raw = (here / "SHA256SUMS").read_bytes()
    _, files = linux.pinned()
    checked = set()
    for digest, path in sources.entries(raw):
        require(not path.is_absolute() and ".." not in path.parts and path not in checked,
                "invalid F03 source manifest")
        require(sources.sha((sources.REPO / path).read_bytes()) == digest,
                f"F03 source mismatch: {path}")
        checked.add(path)
    required = {p.relative_to(sources.REPO) for p in here.glob("*.py")}
    required.add((here / "README.md").relative_to(sources.REPO))
    require(required <= checked and files.keys() <= checked, "incomplete F03 source binding")
    return sources.sha(raw), sources.load(sources.JOURNAL, files), sources.load(sources.DURABILITY, files)


@contextmanager
def file_limit(limit):
    """Kernel per-file guard, not an aggregate quota. Controller is single-threaded."""
    require(len(os.listdir("/proc/self/task")) == 1, "single controller thread required")
    soft, hard = resource.getrlimit(resource.RLIMIT_FSIZE)
    require(soft == resource.RLIM_INFINITY or soft >= limit, "insufficient file limit")
    resource.setrlimit(resource.RLIMIT_FSIZE, (limit, hard))
    try:
        yield
    finally:
        resource.setrlimit(resource.RLIMIT_FSIZE, (soft, hard))


class Location:
    def __init__(self):
        require(os.getuid() != 0 and os.getuid() == os.geteuid(), "unprivileged controller required")
        require("ID=debian" in Path("/etc/os-release").read_text().splitlines(), "Debian required")
        require(PARENT_SUFFIX is not None, "SBC-03: private evidence binding not distributed")
        self.parent = Path(pwd.getpwuid(os.getuid()).pw_dir) / PARENT_SUFFIX
        self.source, self.journal, self.d = pinned()

    @contextmanager
    def checked(self, path=None):
        d = self.d
        path = self.parent if path is None else path
        require(path.is_relative_to(self.parent) and ".." not in path.parts
                and path.resolve(strict=True) == path, "unapproved or redirected evidence path")
        with d.opened("/") as root, d.host_parent(path) as fd:
            mount = d.mount_at(root)
            device = mount.storage
            require(PRIVATE_DEVICE is not None and device[:4] == PRIVATE_DEVICE,
                    "unbound local evidence device")
            d.qualified(root, device)
            require(d.mount_at(fd) == mount, "evidence mount redirection")
            for ancestor in path.parents:
                with d.opened(ancestor) as part:
                    require(d.mount_at(part) == mount, "redirected evidence ancestor")
            block = (Path("/sys/dev/block") / device[2]).resolve(strict=True)
            require(block.name == Path(device[3]).name
                    and "/pci" in str(block) and "/nvme/" in str(block)
                    and (block.parent / "removable").read_text().strip() == "0"
                    and (block.parent / "ro").read_text().strip() == "0",
                    "local nonremovable NVMe backing not verified")
            st = os.fstat(fd)
            actual = path.stat()
            require((st.st_dev, st.st_ino) == (actual.st_dev, actual.st_ino),
                    "evidence descriptor/path mismatch")
            yield fd, mount

    def new(self, label):
        require(label in {"suite", "integrated", *(f"T{n:02}" for n in range(1, 19))},
                "unregistered synthetic test case")
        with self.checked() as (fd, mount):
            st = os.fstatvfs(fd)
            free = st.f_bavail * st.f_frsize
            require(free >= REQUIRED_BYTES and st.f_favail >= REQUIRED_INODES,
                    "insufficient available bytes or inodes")
            require(os.access(self.parent, os.W_OK | os.X_OK, effective_ids=True)
                    and os.fstat(fd).st_mode & stat.S_IWUSR, "evidence parent not writable")
            name = f"mdp01-f03-{label}-{uuid.uuid4().hex}"
            os.fsync(fd)
            os.mkdir(name, 0o700, dir_fd=fd)
            with self.d.opened(name, at=fd) as child:
                self.d.private(child)
                require(self.d.mount_at(child) == mount, "test root mount mismatch")
                os.fsync(child)
            os.fsync(fd)
        return self.parent / name, {"canonical": str(self.parent), "mount": mount.id,
                                   "target": mount.storage.target, "source": mount.storage.source,
                                   "device": mount.storage.device, "fstype": mount.fstype,
                                   "options": sorted(mount.options),
                                   "super_options": sorted(mount.storage.super_options),
                                   "uid": os.getuid(), "mode": "0700",
                                   "available_bytes": free, "available_inodes": st.f_favail}


class Evidence(f01.Evidence):
    """Closed naming/budget for persistent step artifacts, including scratch checkpoint."""

    def __init__(self, location, root, limit):
        super().__init__(location.journal, location.d, root)
        require(limit in (1, STEP_LIMIT), "unsupported synthetic size")
        self.location, self.limit = location, limit
        self.intents = {f01.intent_name(n) for n in range(1, limit + 1)}

    def initialize(self, session, raw):
        # Schema bootstrap is fixed; RLIMIT_FSIZE applies even to its DELETE journal.
        with file_limit(FILE_LIMIT):
            writer = super().initialize(session, raw)
            try:
                writer._conn.execute("PRAGMA temp_store=MEMORY")
                self.settings = self.verify_settings(writer)
                self.sync_commit(0)
                return writer
            except BaseException:
                writer.close()
                raise

    def verify_settings(self, writer):
        conn = writer._conn
        result = {key: conn.execute(f"PRAGMA {key}").fetchone()[0] for key in SQLITE}
        require(result == SQLITE and conn.isolation_level is None and not conn.in_transaction
                and conn.autocommit == sqlite3.LEGACY_TRANSACTION_CONTROL,
                "SQLite write policy or transaction state mismatch")
        return result

    def write(self, name, raw, limit):
        cap = f01.BINDING_LIMIT if name == "binding.json" else f01.INTENT_LIMIT
        require((name == "binding.json" or name in self.intents) and 0 < len(raw) <= limit <= cap,
                "unregistered artifact or evidence bound exceeded")
        super().write(name, raw, limit)

    def publish(self, ordinal, raw):
        require(1 <= ordinal <= self.limit, "checkpoint ordinal exceeds bound")
        super().publish(ordinal, raw)

    def sync_commit(self, ordinal):
        d, j = self.durability, self.journal
        with self.location.checked(self.root) as (root, mount), ExitStack() as stack:
            directory = stack.enter_context(d.opened("journal", at=root))
            receipts = stack.enter_context(d.opened(j.RECEIPTS, at=directory))
            database = stack.enter_context(d.opened(j.DB, at=directory, directory=False))
            files = [database]
            if ordinal:
                files.append(stack.enter_context(
                    d.opened(f"{ordinal:04d}.json", at=receipts, directory=False)))
            for fd in (*files, receipts, directory, root):
                d.private(fd, directory=fd not in files)
                require(d.mount_at(fd) == mount, "commit evidence mount changed")
                os.fsync(fd)


def case_document(journal, root, name, raw):
    require(0 < len(raw) <= DOCUMENT, "case evidence bound exceeded")
    journal.write_receipt(root / name, raw)
    journal.private_file(root / name)
    with (root / name).open("rb") as file:
        require(file.read(DOCUMENT + 1) == raw, "case document readback mismatch")


def read(journal, path, limit=DOCUMENT):
    journal.private_file(path)
    with path.open("rb") as file:
        raw = file.read(limit + 1)
    require(0 < len(raw) <= limit, "case evidence exceeds read bound")
    return raw
