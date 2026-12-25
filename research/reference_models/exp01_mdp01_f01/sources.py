"""Local source pinning and read-only verification of the two Git baselines."""

import hashlib
from pathlib import Path
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
MODELS = HERE.parent.relative_to(REPO)
LEARNER = MODELS / "exp01_g01_f03/learner.py"
JOURNAL = MODELS / "exp01_g01_f02/journal.py"
DURABILITY = MODELS / "exp01_g02_f05_r02/durability.py"
REFERENCE = MODELS / "exp01_g02_f05_r01/protocol.py"
BASELINES = (
    ("SBC-01", "f8d73886990f3ce3647ce07046fd5f5897f92c71",
     "906b7d1364c4eed9a5bce6b21845c286f358d134", 54),
    ("SBC-02", "a392ae13df3472d629600e30764a3b7a30107193",
     "e714e613d84c3e300d627ab89ac7853d454641ee", 40),
)


class Hold(RuntimeError):
    """The synthetic path must not continue."""


def require(condition, reason):
    if not condition:
        raise Hold(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def entries(raw):
    for line in raw.decode("ascii").splitlines():
        digest, path = line.split("  ", 1)
        yield digest, Path(path)


def verify_sources():
    manifest = (HERE / "SHA256SUMS").read_bytes()
    files = {}
    for digest, path in entries(manifest):
        require(not path.is_absolute() and ".." not in path.parts and path not in files,
                "invalid source manifest entry")
        raw = (REPO / path).read_bytes()
        require(sha(raw) == digest, f"source mismatch: {path}")
        files[path] = raw
    require({LEARNER, JOURNAL, DURABILITY, REFERENCE} <= files.keys(), "missing source pins")
    return sha(manifest), files


def load(path, files):
    raw = files[path]
    name = f"_mdp01_{path.stem}_{sha(raw)}"
    if name not in sys.modules:
        module = types.ModuleType(name)
        module.__file__ = str(REPO / path)
        sys.modules[name] = module
        try:
            exec(compile(raw, module.__file__, "exec"), module.__dict__)
        except BaseException:
            del sys.modules[name]
            raise
    return sys.modules[name]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=REPO)


def verify_baselines():
    prior = None
    for name, commit, tree, count in BASELINES:
        require(git("rev-parse", f"{commit}^{{tree}}").strip().decode() == tree,
                f"{name}: tree mismatch")
        inventory = f"research/ECA-01-EXP-01-{name}-Source-Inventory-v0.1.0.sha256"
        verified = set()
        for digest, path in entries(git("show", f"{commit}:{inventory}")):
            require(path not in verified and sha(git("show", f"{commit}:{path}")) == digest,
                    f"{name}: blob mismatch: {path}")
            verified.add(path)
        require(len(verified) == count, f"{name}: inventory length mismatch")
        if prior is not None:
            git("merge-base", "--is-ancestor", prior, commit)
        prior = commit
        print(f"{name}: {count}/{count} inventory blobs; tree {tree}")
    git("merge-base", "--is-ancestor", prior, "HEAD")
    _, files = verify_sources()
    for path, data in files.items():
        if path.is_relative_to(HERE.relative_to(REPO)) or "Minimum-Development-Profile" in path.name:
            continue
        require(git("show", f"{prior}:{path}") == data, f"working source differs from SBC-02: {path}")


if __name__ == "__main__":
    verify_baselines()
