# ECA-01 / EXP-01 — R01 target qualification and R02 development handover
Date: 2026-12-24. Status: R01 reported target PASS; R02 incomplete delivery / HOLD.

## 1. R01 target evidence (owner-provided terminal transcript)
Debian CPython 3.13.5 controller, CPython 3.12.16 isolated learner:
29/29 offline tests, 0.807 s, no skips or reported ResourceWarning, exit 0.
Strict verification exit 0; direct launch refusal exit 2. 8 attempts, 8
commits, 8 checkpoints, 17 isolated exchanges (8 proposals, 8 updates by
prefix reconstruction, 1 fresh final replay), 34 observed process
identities exited; external watchdog completion. Reported retained bytes
35078 (before supervisor acceptance artifact).

| Evidence | SHA-256 |
|---|---|
| Manifest | 52effefb4f4405a362fe46680085369313116ab7c8ea8d11cca13484ea0a10cb |
| Journal head | 485fd06617fdebadf081072a16a646263b32e87afcb80b9b12d72c31d6c85c6b |
| Final checkpoint | b727bd3727340326b6d542ee308bb952d71815f53f15017644814204c963e25b |
| Runtime source inventory (178 files) | 2e7c940dac771fad81c3959f8852a34b0ebabf239d5ca94a28aadaf66d7ff7d7 |
| Staged root inventory (188 files) | ff6183c8ff6e09206e3a0aef9a229ded512abbb13096e126610f70563e3c6a98 |
| _json | b5ccd1a47fd79a144e5d1d1bb347747f86445743952fcab817c8b9d406eda32c |
| _opcode | 51cc2df582ad85de91469ba75392c163eef2a14dc34ee855c381f05351473ec2 |

This is transcription, not a new independent target audit. R01 statically
validates scripted triples; it does not dispatch the W0 transition kernel.

## 2. R02 attempted implementation and observed local results
An additive candidate was implemented using adapter.py, protocol.py,
controller.py and worker.py in exp01_g02_f05_r02. On the local executor:
- actual eight W0 kernel calls and eight real journal commits/checkpoints;
- separate prefix-only learner processes and independent rational oracle;
- 17 successful isolated exchanges, 34 observed inner process exits;
- outer user/mount/PID/network/IPC/UTS/cgroup namespace checks, no socket
  creation, read-only system/input mounts; fault probe with idle descendant,
  verified outer PID namespace init and two observed descendant exits;
- closed host-side journal and checkpoint audit;
- reported retained bytes 39834; observed final success marker.
Local harness used the available CPython 3.12.16 installation instead of
the Dell prefix and bypassed the host tool-ownership precheck solely because
of executor UID mapping. No changes to the learner seccomp allowlist.
Initial nested launch failed because read-only outer procfs prevented
unshare from writing uid_map. Corrected to private writable outer procfs;
inner learner procfs remained read-only. Another local attempt then passed.

The executor disconnected after additional log/layout/attempt checks were
added, before the final unit-test suite ran or the new sources were saved.
The workspace and raw logs were unavailable after reconnect. Do not treat
the observed earlier success as qualification of a delivered artifact.
No R02 source ZIP, final regression count or target PASS can be asserted.

## 3. OpenCode handover — implement prospectively on Dell
Work only in new research/reference_models/exp01_g02_f05_r02 and new
research reports; do not edit prior sources, historical evidence, ECA
baseline, seeds or release gates.

A. Pin existing F05-R01 controller and transitive source dependencies.
Use the actual fixture._transition_spec only for the eight predeclared
synthetic triples:
plain observe plain; plain explore marked; marked observe marked;
marked explore plain; plain switch plain; plain observe plain;
plain explore marked; marked switch marked.
Controller holds private state and verifies actual observation, fixed
action, kernel result. Count attempt before proposal; durable journal
prepare before tentative pure transition; commit and audit before update;
verify exact independent rational model and persist checkpoint before
advancing private state. Any mismatch or uncertainty: absorbing HOLD,
retain pending/committed evidence, no retry/resume.

B. New learner protocol: canonical bounded anonymous pipe, max 2048 bytes,
one request per process; identity, manifest binding, sequence, current
observation for PROPOSE, verified past triples only. No private state,
fixture, adapter, script, future outcomes, database or receipts in learner
root. Reuse F03 pure learner and inner R01 isolation (including all kernel
probes, source/runtime staging, seccomp, 128 MiB AS, 8 s CPU). Separate
R02 synthetic session prefix; seed=null. Independent controller oracle
calculates expected proposal/checkpoint from actual verified prefix. No
adaptive action dispatch; action must agree with predeclared fixed vector.

C. Whole-session isolation: host preflight exact tools and source pins;
private staged snapshot of controller/dependencies/learner root. Outer
unshare --user --map-root-user --net then bwrap with mandatory user/PID/
IPC/UTS/cgroup namespaces, uid/gid 65534, all capabilities dropped,
die-with-parent, clean environment, read-only root, /usr and staged input,
private bounded tmpfs, exclusive private evidence-dir bind. Fresh procfs
writable for trusted nested uid_map; inner procfs read-only. Outer seccomp
deny socket/connect/bind/listen/accept/accept4/io_uring_setup, no connect
attempt even on failure. Outer filter is a denylist for trusted controller,
not arbitrary code containment. Do not disable nested user namespaces
outside the learner. Verify namespace differences, capability state,
NoNewPrivs, seccomp, mount properties, no home/outside canary, only fd 0–2,
socket creation denial, fresh evidence root before one-shot host handshake.

D. Host observes exact outer PID namespace init using /proc and pidfd
before authorizing the fixed test. External monotonic deadline 120 s
from launch; separate 4 s synthetic timeout fault probe with idle forked
descendant. Kill namespace init via pidfd on timeout and reap launcher;
verify observed descendant exits. Fixed 8 attempts/8 completed, no retry,
controller 512 MiB AS per process, 60 s CPU, 64 KiB per-file limit, 16 MiB
private retained logical output monitored externally with reserves. This
is NOT a hard filesystem quota or aggregate memory/CPU cgroup. Host staging
and post-audit outside deadline; document limitations. Retain failure logs
and journal; no supervisor acceptance until clean exit, exact ordered
markers, unchanged sources/staging, closed journal audit, eight attempt
records, eight exact checkpoints, fresh final replay and bounded evidence
inventory. Store private evidence outside Git, including incomplete runs.

E. Test malicious/invalid frame shapes, future-field rejection, exact
prefix replay, no kernel call before prepare, wrong action/observation,
wrong kernel outcome, lost commit return, pending intent, update failure,
checkpoint failure, stale response, receipt/checkpoint tamper, ninth
attempt, deadline/output cap, CLI refusal. Actual outer timeout with no
learning, synthetic fixed eight-step positive run only. Negative direct
entry exit 2, no override/fallback. Run offline:
  /usr/bin/python3 -B -W error::ResourceWarning -m unittest -v
  /usr/bin/python3 -I -S -B -W error::ResourceWarning controller.py --verify-development-only
  /usr/bin/python3 -I -S -B controller.py
Use strict tool/runtime path checks on Dell; record both outputs and hashes.
No network, no exploration, no pilot. Do not commit/push unless separately
authorized. If any boundary fails, STOP.

## 4. Decision
R01 reported target PASS, R02 development candidate not delivered and final
regression OPEN. Hard aggregate resource quota and stable independent
retention still unqualified. EXP-G02 HOLD, EXP-G03 NOT AUTHORIZED,
PRQ-10 HOLD-NOT-AUTHORIZED. No ECA-01 baseline or seed modification.
