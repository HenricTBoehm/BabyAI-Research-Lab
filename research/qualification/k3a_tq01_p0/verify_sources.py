"""Verify the inherited local source and artifact pins without executing them."""

import hashlib
import os
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / "research/qualification/k3a"
TQ01 = ROOT / "research/qualification/k3a_tq01"
# SBC-03 does not distribute the historical private archive locations.
ORIGINAL = BUILD = REBUILD = None
BASELINES = (
    ("01", "f8d73886990f3ce3647ce07046fd5f5897f92c71",
     "906b7d1364c4eed9a5bce6b21845c286f358d134", 54,
     "ab697765825f907d00791f5a16594664e9f176974bbc7583fb62b8f9a0764f09"),
    ("02", "a392ae13df3472d629600e30764a3b7a30107193",
     "e714e613d84c3e300d627ab89ac7853d454641ee", 40,
     "40024015c56ced782ab0b4499de0c19a93b5dfdea17f4d191a291010914d1bcf"),
)


def git(*args):
    return subprocess.check_output(
        ["git", *args], cwd=ROOT, timeout=30,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_NO_REPLACE_OBJECTS": "1"},
    )


def require(condition, label):
    if not condition:
        raise SystemExit(f"verification failed: {label}")


def verify(data, expected, label):
    require(hashlib.sha256(data).hexdigest() == expected, label)


def rows(data, count):
    lines = data.decode().splitlines()
    require(len(lines) == count, f"manifest length (expected {count})")
    return [line.split("  ", 1) for line in lines]


def verify_local(manifest, count, base, expected=None):
    data = manifest.read_bytes()
    if expected is not None:
        verify(data, expected, manifest)
    for expected_hash, name in rows(data, count):
        source = base / name
        verify(source.read_bytes(), expected_hash, source)
    print(f"{manifest.name} ({manifest.parent.name}): {count}/{count}")


def main():
    require(ORIGINAL is not None and BUILD is not None and REBUILD is not None,
            "SBC-03: private K3-A archive locations not distributed")
    for number, commit, tree, count, expected in BASELINES:
        require(git("rev-parse", commit + "^{tree}").decode().strip() == tree, f"SBC-{number} tree")
        name = f"research/ECA-01-EXP-01-SBC-{number}-Source-Inventory-v0.1.0.sha256"
        manifest = git("show", f"{commit}:{name}")
        verify(manifest, expected, name)
        for expected_hash, path in rows(manifest, count):
            verify(git("show", f"{commit}:{path}"), expected_hash, path)
        print(f"SBC-{number}: {count}/{count} (commit blobs)")
    sbc01, sbc02 = (entry[1] for entry in BASELINES)
    git("merge-base", "--is-ancestor", sbc01, sbc02)
    require(git("rev-parse", "HEAD").decode().strip() == sbc02, "HEAD")
    git("diff", "--exit-code", "HEAD", "--")
    git("diff", "--cached", "--exit-code", "HEAD", "--")

    verify_local(TQ01 / "SHA256SUMS", 7, ROOT,
                 "e6763062d19199461fbbdb0e6636aaa98f553759cf25f95addde7d14596e6f1c")
    pins = (TQ01 / "SOURCES.md").read_text()
    links = re.findall(r"\[[^\]]+\]\(([^)]+)\).*?`([0-9a-f]{64})`", pins)
    require(len(links) == 6, "K3-A documentation pins")
    for name, expected in links:
        verify((TQ01 / name).read_bytes(), expected, name)
    verify_local(OLD / "SHA256SUMS", 28, ROOT)
    require((ORIGINAL / "SHA256SUMS.original").read_bytes() == (OLD / "SHA256SUMS").read_bytes(),
            "copy of original manifest")
    verify_local(ORIGINAL / "SHA256SUMS.bound", 28, ORIGINAL,
                 "875fd8be90052bed68155e9f1e95de44d5e8ae6c7c12ab9c592f0c60e95e2847")
    verify_local(ORIGINAL / "SHA256SUMS.build-directories", 25, ORIGINAL,
                 "0f97abece3c6648a01b69a6902de59823af520346c89d76efdcfc27e19e9ad03")
    draft = Path.home() / "Downloads/ECA-01-EXP-G02-F07-F03-R02-K3-A-Protected-Process-Domain-Qualification-Plan-v0.1.0.md"
    verify(draft.read_bytes(), "dba3927743c076fbdd78519a56c6b553db7296b1747b3388a8ceea2b1c370782",
           "historical v0.1.0 draft")
    for name in ("k3a-worker", "k3a-coordinator", "libk3a-observer.a"):
        artifact = (BUILD / name).read_bytes()
        require(artifact == (REBUILD / name).read_bytes()
                == (ORIGINAL / BUILD.relative_to("/") / name).read_bytes(), name)
    print("Historical K3-A documentation, draft and original/rebuild deliverables verified.")


if __name__ == "__main__":
    main()
