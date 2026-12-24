# EXP-G02-F01-R01 — Dependency Discovery Qualification
Version 0.1.0 | 2026-12-24 | Development only

## 1. Target evidence and disposition

The Debian target reported 14/14 G02-F01 contract tests passing, followed by
HOLD (exit 2) during dependency discovery. The subsequent operator-provided
`LC_ALL=C /usr/bin/ldd` transcript reports normal resolved dependencies for the
interpreter, _socket, _blake2, _decimal, _hashlib and math. For precisely
_json.cpython-312-x86_64-linux-gnu.so and
_opcode.cpython-312-x86_64-linux-gnu.so it reports one line, "statically linked",
and exit 0. No unresolved dependency appears in that transcript. This explains
the strict prior parser's rejection; the transcript alone does not establish
the absence of external ELF dependencies or a successful isolated learner probe.

## 2. Additive correction

The new directory exp01_g02_f01_r01 contains a narrow staging adapter and tests.
It does not replace the original G02-F01 or G01-F01-R01 code. It reads and
verifies the exact prior G02-F01 launcher and worker bytes before execution:
- isolate_learner.py: bc3d44177c0e0853a82c095dc7402aefe76c50da74f19cae1671a3ac5c649122
- worker_probe.py: 01d9ae7e06201f2f19291304c819a3cea298f95babf96110fec21676377ba05b

The previous G02-F01 source pins for G01-F01-R01 and F03 remain in force.
Only the two named extensions can take the new branch. It requires a successful
ldd process, no stderr and exactly one stripped line "statically linked".
The source must equal the previously staged extension byte-for-byte. A bounded
ELF64 little-endian x86-64 ET_DYN structural inspection requires a mapped
PT_DYNAMIC table, no PT_INTERP, allowed dynamic tags, mapped symbol and string
metadata and a terminating DT_NULL. DT_NEEDED, RPATH, RUNPATH, AUDIT, FILTER,
AUXILIARY, VERNEED, unrecognized tags and malformed layouts are refused. This is
a narrow structural check for external ELF dependency declarations, not a
general ELF validator or proof that arbitrary executable code is safe.
Resolved dynamic outputs still use the original resolver.

The same historical namespace, seccomp, private filesystem, resource limit,
fixed synthetic learner probe and report validation are retained. The wrapper
checks source and staged inventories across the execution and prints the
accepted extensions and their hashes. No new system dependency is required.
No failure permits a fallback execution outside the sandbox.

## 3. Development evidence (not target qualification)

- 16/16 new tests on CPython 3.13.5 and 3.12.16; no skips or reported
  ResourceWarning.
- Original G02-F01 tests: 14/14 on CPython 3.13.5.
- Real local ldd and ELF adapter checks on a freshly compiled benign
  dependency-free synthetic shared object copied under each of the two allowed
  names: 2/2 accepted. This fixture is not a CPython extension and was not
  imported or executed by the learner. It is not shipped.
- Strict local development CLI: HOLD exit 2, because the execution environment
  maps system-tool ownership differently (bwrap ownership/mode check fails).
- A separate local test harness substituted the container-specific interpreter
  installation prefix and bypassed the container's tool ownership check ONLY.
  Under these disclosed harness exceptions, all 42 kernel/learner probe checks
  passed. The local real CPython extensions were dynamically linked and thus
  the static-extension count was zero. This is not a strict or target PASS.
- Default CLI refusal: exit 2. CPython 3.12 as controller: exit 2.

The actual Dell ELF objects, their static-branch acceptance and their joint
kernel/learner qualification have not yet been verified by this revision.
The original G02-F01 target HOLD is not cleared by the above evidence.

## 4. Prospective Debian acceptance

From the repository root, extract the package without overwriting existing
files. The earlier G01-F01-R01, F03 and G02-F01 directories must be present
with their pinned sources. From research/reference_models/exp01_g02_f01_r01:

```bash
/usr/bin/python3 -B -W error::ResourceWarning -m unittest -v
echo $?
/usr/bin/python3 -I -S -B -W error::ResourceWarning \
    isolate_learner_r01.py --verify-development-only
echo $?
/usr/bin/python3 -I -S -B isolate_learner_r01.py
echo $?
```

Expected: 16/16 tests, exit 0; two ELF NO-NEEDED VERIFIED lines with the target
extension SHA-256 values, STATIC-EXTENSION VERIFIED COUNT 2, all 42 original
probe PASS markers, complete inventories and exit 0; default launch refusal
exit 2. Unexpected static counts, source hashes, evidence, missing markers,
or any error require investigation and HOLD rather than weakening checks.
Record the actual transcript separately. No installation or network is
required.

## 5. Release boundary

Only synthetic development tests are in scope. No exploration session,
pilot seed, network connection, baseline modification, or operational
authorization was introduced. EXP-G02-F01 target qualification remains OPEN;
EXP-G02 remains OPEN; EXP-G03 remains NOT AUTHORIZED. PRQ-10 remains
HOLD-NOT-AUTHORIZED.
