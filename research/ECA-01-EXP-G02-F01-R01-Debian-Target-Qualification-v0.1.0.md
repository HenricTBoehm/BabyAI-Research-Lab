# EXP-G02-F01-R01 — Debian target qualification
Version 0.1.0 | 2026-12-24 | Synthetic development evidence

## Evidence provenance
This report records the operator's pasted terminal transcript from the Dell
Debian target, not a separately retrieved raw log. The author of this report
did not rerun or independently inspect that machine. Target platform context:
Debian 13.7; controller CPython 3.13.5, isolated learner CPython 3.12.16.
The additive R01 package was extracted with unzip -n.

## Results
| Check | Observed result |
|---|---|
| R01 regression | 16/16, 0.011 s, exit 0, no skips or reported ResourceWarning |
| Strict development invocation (-I -S -B) | exit 0 |
| Static-extension verification | count 2 |
| Kernel and fixed learner checks | 29 + 13 = 42 PASS markers |
| Default invocation | exit 2, EXP-G03 NOT AUTHORIZED |

The prior unresolved-ldd-line HOLD is resolved in this tested R01 development
path. The transcript includes all seven namespace checks, identity,
capabilities, no-new-privileges, seccomp, private environment and PID/FD view,
outside-canary invisibility, denied INET and UNIX socket creation, denied fork,
read-only runtime/root/proc, bounded scratch and resource limits. The fixed
learner checks cover PID1, pinned module, private sources absent, no controller
imports, deterministic proposal and synthetic arithmetic, model fingerprint,
invalid message refusal, stable namespaces/security state, no extra resources,
and stdin EOF with no IPC.

## Exact recorded SHA-256 values
| Evidence | SHA-256 | Count |
|---|---|---|
| _json.cpython-312-x86_64-linux-gnu.so | b5ccd1a47fd79a144e5d1d1bb347747f86445743952fcab817c8b9d406eda32c | 1 |
| _opcode.cpython-312-x86_64-linux-gnu.so | 51cc2df582ad85de91469ba75392c163eef2a14dc34ee855c381f05351473ec2 | 1 |
| Runtime-source inventory | 2e7c940dac771fad81c3959f8852a34b0ebabf239d5ca94a28aadaf66d7ff7d7 | 178 |
| Staged-root inventory | 32bc373b29067179293de55cb4d2fd1f51ee35cef543a71adb6b6612bcce13cc | 187 |

The hashes are transcribed, not reconstructed. They bind the reported target
run; no claim is made that every host must produce the same inventory.

## Disposition
F01-R01 strict target synthetic development qualification: PASS as reported.
The former F01 target HOLD is resolved by the additive revision, not by
changing the prior historical source. F01's prior stdin-EOF/no-IPC probe
does not qualify a live communication channel. G02 remains OPEN; EXP-G03
NOT AUTHORIZED; PRQ-10 HOLD-NOT-AUTHORIZED. No exploratory session, operational
custody qualification, seed release change or pilot occurred. No claim is
made here about a fresh byte comparison of the entire ECA-01 baseline.
