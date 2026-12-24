# EXP-G02-F02 — Debian target qualification
Version 0.1.0 | 2026-12-24 | Synthetic development evidence

## Provenance
This report records the operator-pasted terminal transcript, not independently
retrieved raw evidence or a repeated execution on the Dell. Platform context:
Debian 13.7; system CPython 3.13.5, isolated CPython 3.12.16.
Extraction used unzip -n.

## Results
| Check | Observed |
|---|---|
| F02 regression | 28/28, 0.919 s, exit 0, no skips or reported ResourceWarning |
| Strict development invocation (-I -S -B) | exit 0 |
| Static-extension verification | count 2 |
| Kernel report | 29 PASS markers |
| Controller report | 4 PASS markers |
| Default invocation | exit 2, EXP-G03 NOT AUTHORIZED |

The complete F01 kernel report includes seven namespaces, no capabilities,
no-new-privileges, seccomp, private filesystem/PID/FD view, socket/fork denials,
read-only root/runtime/proc, bounded scratch and resource limits.
The four F02 markers are bounded-pipe-exchange,
exact-session-sequence-request-binding, exact-fixed-proposal-zero-updates,
clean-eof-and-exit. No learning update was made.

## Exact recorded evidence
| SHA-256 field | Value | File count |
|---|---|---|
| _json.cpython-312-x86_64-linux-gnu.so | b5ccd1a47fd79a144e5d1d1bb347747f86445743952fcab817c8b9d406eda32c | 1 |
| _opcode.cpython-312-x86_64-linux-gnu.so | 51cc2df582ad85de91469ba75392c163eef2a14dc34ee855c381f05351473ec2 | 1 |
| Request | 5b147d91c051ffc4ad4cdc9a05fc497b2fd5a166581a192baf0627aa9d21e12d | n/a |
| Runtime-source inventory | 2e7c940dac771fad81c3959f8852a34b0ebabf239d5ca94a28aadaf66d7ff7d7 | 178 |
| Staged-root inventory | cb9ad623362734c7779bb4a506caf6a0759db1495f30eee76b85e0be59c8d814 | 188 |

The extension hashes and source inventory match the reported F01-R01 target
run. The staged count increases by one as specified (new protocol file;
replaced probe). Request digest is session-specific. These are transcribed
values, not reconstructed hashes.

## Disposition
F02 strict target synthetic development qualification PASS as reported.
No target test exception reported. Transport fault fixtures passed, but they
do not establish real sandbox process-tree teardown in all faults. That
remains for F04. No authenticated remote transport, sustained learner service,
independent custody or empirical learning result is established. EXP-G02
OPEN; EXP-G03 NOT AUTHORIZED; PRQ-10 HOLD-NOT-AUTHORIZED.
