# EXP-G02-F01 – Isolated Learner Process Qualification v0.1.0

2026-12-24 · **Development candidate – strict Dell target reproduction OPEN**

## 1. Owner scope

Owner: "Bitte EXP-G02-F01 – Separaten Learner-Prozess innerhalb der geprüften Linux-Isolation implementieren und verifizieren. Nur synthetische Entwicklungstests, keine explorativen Lernläufe, keine Netzwerkverbindung und keine Pilotfreigabe. 🙏🏻"

This additive package introduces a fixed Linux-isolated F03 learner
development probe, not a general learner runner. Only synthetic arithmetic
and security checks may execute. No environment/fixture call, seed, pilot
manifest, learner-environment loop, genuine F02 receipt, experience journal
or actual exploratory learning. No external connection, installation, host
policy change, Git publication or baseline change.

The F03 target qualification and 66 byte-identical ECA-01 baseline files
were reported by the Owner separately. Here all 20 members of the five
original EXP development packages are verified byte-identical. No original
source or historical report has been changed. The new package needs the
original R01 and F03 siblings already present.

## 2. Architecture and identity

Host-side controller: exact unprivileged Debian system CPython 3.13.5,
-I -S -B, original R01 platform and root-owned system-tool checks.
Child: exact trusted local CPython 3.12.16 copied into a private minimal
root; the passwd-home pinned installation remains unchanged. The child
runs as namespace PID 1 and UID/GID 65534. No new runtime build.

G02-F01 reads and checks SHA-256 of exactly three known local predecessor
sources before compiling the pinned R01 isolate module on the host:

| Source (relative to research/reference_models) | SHA-256 |
|---|---|
| exp01_g01_f01_r01/isolate.py | bcbb868f12831bb1e093f4ae724c1df1242d1a44966e77bef24701712856e1b6 |
| exp01_g01_f01_r01/probe.py | c30daf5e425cdd060f1aaf0e0b91e6cf20ca2ba6edf465c659261791bdb1c7c6 |
| exp01_g01_f03/learner.py | f22a4218720857819b98ece9c23b0a37eeeebcede0d3fe9211cb5d31a5a2fe99 |

No command-line source override. The host reuses that exact R01
requirements(), runtime_sources(), dependencies(), create_filter(),
command(), limits() and validate_report() implementation. In particular,
the network namespace construction, Bubblewrap command, syscall allowlist,
resource limits and no-fallback policy are not relaxed. Host process invokes
only the fixed R01 command and new fixed synthetic worker staged as /probe.py.
The original R01 probe is staged byte-identical as /r01_probe.py, and the
original F03 pure model as /learner.py. Worker checks both child source hashes
again and compiles only those fixed bytes.

Staging adds an explicit finite list of standard library source files needed
for dataclasses, fractions, hashlib, JSON, re and their import dependencies.
Exactly six additional native extensions are selected: _blake2, _decimal,
_hashlib, _json, _opcode and math. Existing R01 _socket is included solely
for non-connection denial tests. ELF dependencies are enumerated by the
original trusted ldd routine for the fixed local interpreter and selected
extensions; unexpected/missing dependency stops. No bulk stdlib, home,
checkout, broad /usr/lib tree, sqlite3, ctypes, subprocess, F02 journal or
host controller mounted. The explicit inventory may differ across actual
trusted CPython builds; if required files or native extension names are
missing on Dell, stop. Do not copy arbitrary files, use a fallback runtime
or change the qualified interpreter to make a test pass.

Root and proc are readonly, private scratch tmpfs 16 MiB, no host write
mount. Runtime and staged file inventories are checked before/after, as
are predecessor and worker source bytes and an outside synthetic canary.
The stage is disposable after verification and not a persistent custody
area. Host-side stdout/stderr are temporary regular files; stdin is
DEVNULL; no live request/response transport exists in this step.
Only the seccomp FD is passed to the launcher and consumed; child verifies
exactly three live FDs. No network connection attempted; the inherited R01
socket tests attempt creation only, and close an unexpected unconnected
socket prior to stopping.

Original R01 limits remain: RLIMIT_AS 128 MiB (virtual address space, not
RSS or cgroup quota), CPU 8 s, file size 64 KiB per regular file, core zero,
20 s host subprocess timeout, private tmpfs 16 MiB. No claims of aggregate
file count/CPU quota, hostile-host defense or general arbitrary-code sandbox.

## 3. Fixed learner probe sequence

1. Require namespace PID 1, exact staged executable string and fixed outer
   namespace argument count; direct child invocation elsewhere refuses.
2. Run the exact pinned R01 probe within this very same child process.
   Require all 29 R01 evidence markers.
3. Load the exact pinned F03 learner in that process, not on the host.
   Check source location, absence of journal/controller/private input paths
   and prohibited extra runtime modules.
4. Initialize artificial digest identities (fixed strings
   G02-F01-SYNTHETIC-ARITHMETIC-PROBE and G02-F01-SYNTHETIC-GENESIS);
   these are not an F02 session/receipt, run assignment, seed or
   authorization. Check one predetermined proposal for plain: uniform
   distribution, observe, unchanged state.
5. Present a single fabricated F02-shaped *arithmetic test frame* with
   predetermined before/action/after = plain/observe/marked. It is not
   an actual persisted record and never claims genuine F02 authority.
   The pure module is being tested, not invoked by a live controller.
   Expected pre-update probabilities 1/3 each, Brier 2/3, post-update
   probabilities (1/4,1/2,1/4), exactly one synthetic increment, other
   cells unchanged and exact predetermined head/model fingerprints
   calculated separately from the declared one-record arithmetic.
6. Verify malformed EXECUTE request is denied; check same PID, local
   process view, stable namespaces, zero capabilities/no_new_privs/
   seccomp, live FD set and stdin EOF again after model execution.
7. Terminate, validate unique expected markers and exit 0 with empty stderr.
   Compare source and stage inventories, outside canary. No continuation.

This one fixed arithmetic test neither uses a world transition nor generates
a feedback trajectory. It does NOT release the pure model's raw commit
interface for general callers. F02 persistence checking and authenticated/
bounded live IPC are separate integration requirements. A structurally
consistent message or fingerprint is not an authorization or durability
proof. No journal content is visible to the child.

Exact synthetic hashes:
- head dda2e98f12ec3ada99b495d581d48f82c08de58ece2dbe5b2a527191bfc229e5
- model 5b9bf43928070820b460c4a1553650a56fac77f0f0f0bc237c0db6fca24141c6

## 4. Tests and evidence

Local development container: Debian 13.7 x86_64, Linux 6.18.64,
system CPython 3.13.5, separate CPython 3.12.16, Bubblewrap 0.12.0,
util-linux 2.41.5 and libseccomp.so.2.

| Check | Result |
|---|---|
| New contract tests under system 3.13.5 | 14/14 PASS, no skips, no ResourceWarning |
| Additional contract regression under container 3.12.16 | 14/14 PASS, no skips, no ResourceWarning |
| Actual fixed isolated child (container harness only) | 42/42 PASS: 29 R01 + 13 G02-F01 |
| Unmodified R01 reference tests | 22/22 PASS |
| Unmodified F03 tests under both runtimes | 32/32 each PASS |
| Earlier EXP packages | all 20 original members byte-identical |
| Strict CLI in container | HOLD exit 2, mapped tool ownership |
| Wrong controller runtime (3.12.16) | HOLD exit 2 |
| CLI without development flag | refusal exit 2 |
| Direct worker outside sandbox | refusal exit 2 |
| Strict Dell target probe | OPEN |

Harness caveat: this container maps system files to UID 65534 and CPython
3.12.16 is at a different installation path than the Dell target. Only in
the local test harness, the exact loaded R01 module's check_tools() was
replaced with a no-op and pinned_prefix() pointed at the container's existing
trusted 3.12.16 installation. All other requirements, the actual namespace/
seccomp/mount setup, UID/capabilities, limits, original R01 probe and fixed
F03 arithmetic and postchecks stayed active. The strict CLI was separately
tested and refused. Neither exception is accepted by the delivered CLI.
Do NOT use these harness adaptations on Dell. Container result does not
close the target gate.

Actual container inventory digests (not expected to equal another trusted
CPython installation or different system dependencies):
- Runtime source 178 files: e0a4995ce053f7cbc5e12e67f7ea820a7f3a9b4d01cf5aa7ae45c292e02a242b
- Staged root 187 files: 52628b261972ed0679772208f6675d13bd0dd2d688195b7975299341942edda6

The 14 tests cover exact predecessor pins, modified source rejection, fixed
CLI and unconditional refusal, reuse of namespace command, exact staged
selection with no journal/broad runtime, missing/escaped dependency, strict
evidence parser, nonzero exit/stderr, and direct worker refusal.
Synthetic stage fixtures are ordinary files, never executed. The actual
kernel probe separately exercises the exact unchanged F03 module in the
child. No verification against a malicious arbitrary program or hostile
host administrator.

## 5. Target reproduction

No installation or network needed; existing R01 and F03 package siblings
must match exact pins. From repository after unzip -n of additive package:

    cd research/reference_models/exp01_g02_f01
    /usr/bin/python3 -B -W error::ResourceWarning -m unittest -v
    echo "$?"
    /usr/bin/python3 -I -S -B -W error::ResourceWarning isolate_learner.py --verify-development-only
    echo "$?"
    /usr/bin/python3 -I -S -B isolate_learner.py
    echo "$?"

Expected 14/14 PASS, exit 0; strict fixed isolated child 42 markers,
original R01 synthetic terminal plus G02-F01 synthetic terminal,
runtime inventories, final G02-F01 DEVELOPMENT ISOLATION PROBE PASS;
EXP-G03 NOT AUTHORIZED, exit 0. Direct CLI refusal exit 2.
On missing dependencies, pin mismatch, tool ownership/policy refusal, any
marker missing/duplicate, unexpected stderr, timeout or other deviation:
STOP and document. Do not sudo, install packages, change CPython, alter
kernel policy, allow sockets, weaken seccomp flags or bypass requirement
checks. Target report must bind actual installed source/runtime and capture
complete output privately. This is a fixed probe qualification, not an
exploratory permission.

## 6. Disposition

- EXP-G02-F01: development implementation prepared, structural tests PASS;
  actual kernel learner probe PASS within disclosed container harness;
  strict Dell reproduction OPEN.
- EXP-G02-F02: bounded live IPC between trusted controller and isolated
  learner OPEN. No live IPC implemented here; stdin DEVNULL and stdout
  evidence only.
- EXP-G02-F03: authenticated application-level binding of F02 evidence to
  actual process messages, actual F01 bounds, model state and stop/recovery
  OPEN. Local F02 hashes do not independently certify latest-head authority.
- EXP-G02-F04: integrated negative tests and final qualification OPEN.
- EXP-G02 OPEN, EXP-G03 NOT AUTHORIZED, EXP-G04/G05 BLOCKED.
- PRQ-05 Seed Freeze v2 unchanged, OC01–OC12 OPEN, PRQ-07 HOLD,
  PRQ-10 HOLD-NOT-AUTHORIZED.
- No exploratory learning, actual network connection, pilot, custody
  change, release, or Git publication.

## 7. Candidate source SHA-256 inventory

```text
bc3d44177c0e0853a82c095dc7402aefe76c50da74f19cae1671a3ac5c649122  research/reference_models/exp01_g02_f01/isolate_learner.py
4c47e6d20a87adb6ae4420a24b664b69958ae0f4e4a09266b5d5507cc15335e8  research/reference_models/exp01_g02_f01/test_isolate_learner.py
01d9ae7e06201f2f19291304c819a3cea298f95babf96110fec21676377ba05b  research/reference_models/exp01_g02_f01/worker_probe.py
```
