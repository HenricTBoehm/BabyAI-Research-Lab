# EXP-G02-F05-R01 — Bounded Multi-Step Integration and Session Qualification
Version 0.1.0 | 2026-12-24 | SYNTHETIC DEVELOPMENT ONLY

## Scope and architectural decision
Owner authorized R01 implementation and synthetic verification with candidate
limits from F05; no network, exploration or pilot release. The previous
F05 review found that F03's legal synthetic arithmetic test did not represent
a W0 transition. R01 therefore tests a fixed, predeclared eight-record script
whose triples are checked against the pinned static W0 specification. It
does not call _transition_spec, initialize an executable world, dispatch an
action or generate an outcome in response to a learner. A real adaptive
environment adapter remains absent and unauthorized. It is not presented as
a protected exploration run.

The eight triples (before/action/after) are constants:
plain/observe/plain, plain/explore/marked, marked/observe/marked,
marked/explore/plain, plain/switch/plain, plain/observe/plain,
plain/explore/marked, marked/switch/marked. These are scripted test vectors,
not generated experiences. Static table lookup verifies legality from
candidate start and continuity; e.g., observe is always a self-loop.
Exact expected proposals derived independently using rational counts, losses,
progress and visits; any disagreement stops rather than changing the script
to accommodate the learner. No model or fixture seed; random transport token
is only a synthetic identity, never an assignment seed or policy/fixture RNG.

## Integration
Additive exp01_g02_f05_r01 directory. Pins previous F04 controller, G01
fixture, protocol and worker; transitive historical pins checked. Same kernel
command, namespace, seccomp and learner limits. Stage only fixed probe,
protocol, pinned learner and runtime; no fixture transition table or journal
mounted into child. The fixed script itself is visible as development
test data, so this is not a qualification of hidden-world information flow
for actual exploration. Controller validates static fixture without executing
its transition kernel.

Fresh session manifest binds scope, script, fixture, policy, seed=null,
limits, controller/source hashes, staged/runtime inventory and independent
identity. Historical journal schema is reused (internal max_steps=64);
R01 enforces 8 externally. Attempts are counted and written durably before
proposal; no ninth attempt. One actual journal writer and one serial
session. At each step:
1. audit actual closed transaction prefix against expected head, records and
   detached receipts; check prior checkpoint hashes and resource reserve;
2. fixed isolated PROPOSE request replays only the previously verified prefix,
   exact deterministic proposal compared to independently computed expected
   response and fixed action;
3. prepare intent and confirm the predetermined scripted outcome; verify exact
   receipt, count, head and read-only audit before any update message;
4. new isolated VERIFY-PREFIX reconstructs committed prefix and verifies
   exact model hash and response binding; no autonomous action dispatch;
5. exclusive checkpoint write, fsync, directory fsync, readback and audit.
   Retain each accepted checkpoint hash; recheck before further issue.
   No next step until completion; on any exception the session becomes HOLD.
Writer closed at end. Fresh isolated final replay checks all 8 records;
prior checkpoint contents compared to independently reconstructed canonical
states, unchanged journal, no additional record. Each of 17 child processes
replays a bounded prefix from genesis (8 proposals, 8 committed prefix
checks, 1 final reconstruction). Repeated *verification computations* are
not additional experiences or incremental learned-state updates. Checkpoints
are complete model states bound to the manifest/head; no operational restart
or checkpoint resume API. Partial/uncertain artifacts retained, no automatic
retry. Child terminal candidate is distinct from watchdog acceptance file;
no acceptance on watchdog failure.

## Limits and safety boundary
- 8 attempted/8 completed records; one serial scripted session, no parallel
  sessions, no automatic retry/resume. Fresh evidence directory outside Git.
- Separate host supervisor forks fixed qualification child, monotonic 120 s
  deadline includes child staging, journal, communication and checkpoint work
  (parent preflight and final evidence publication outside deadline).
  Polls every 25 ms; stops child via pidfd on timeout or output violation,
  bounded observed-descendant cleanup. Individual transport max 20 s or
  remaining session time, r01 child limits 128 MiB address space, 8 s CPU per
  child, 64 KiB file-size and 16 MiB private scratch. Target observed pidfds
  per exchange and launcher cleanup; not a hard aggregate CPU or host RAM cap.
- 16 MiB retained logical file-byte cap, per-artifact bounds (8 KiB), journal
  historical 1 MiB SQLite + bounded receipts, 2 MiB reserve before mutations,
  polling supervisor. Temporary staging/scratch not counted in retained
  logical bytes; not an actual filesystem quota. The fixed trusted writer
  has bounded writes; monitor can detect rather than prevent arbitrary
  concurrent/excessive writes between polls.
- Entire host/controller process is trusted local development code: it makes
  no network connection; only the learner is OS-network-isolated by existing
  kernel policy. No whole-session outer network namespace or cgroup asserted.
  Snapshot descendant cleanup is not a universal proof against escapes or
  PID reuse races; no real-controller-kill test of actual sandbox descendants
  in this revision. Supervisor fault fixtures are fixed local doubles.
- Evidence directory under /tmp retained on success/failure, mode 0700,
  outside repo, may be cleared by host. Not qualified long-term custody.
  No power-loss, concurrent host adversary, independent restart or latest-head
  authority claimed. No pilot data or historical seed inventories used.

## Verification
- 29/29 tests on CPython 3.13.5 (0.373 s) and CPython 3.12.16 (0.387 s),
  no skips or reported ResourceWarning. Static W0 check, impossible observe
  transition denial, malformed/foreign prefixes, independent exact learner
  replay, eight real journal commits with fixed transport doubles, ninth
  refusal, bad action, invalid/missing result, missing receipt at readiness,
  stale response, checkpoint/manifest tampering, duplicate issue, no
  overwrite, lost commit return, time/output limits and watchdog tests.
- Actual integrated local run: 8/8 scripted attempts, 8/8 audited commits,
  8/8 persisted model checkpoints, 17/17 isolated exchanges with two observed
  process identities exited per exchange, fresh final prefix reconstruction,
  watchdog completion. Retained bytes before final supervisor file: 35078.
  Container-only harness substitutions: pinned local 3.12 prefix and skipped
  tool ownership preflight (mapped bwrap UID); no shipped code, namespace,
  seccomp or resource policy changes. Local static-extension count 0. Strict
  local default development preflight HOLD on bwrap ownership. Target strict
  verification OPEN. No W0 transition call, external action or exploration.
- No new executable release path. Default CLI and unsupported arguments
  refuse with exit 2. Source pins preserved; no Git publication or ECA-01
  baseline change.

## Target acceptance
Extract with unzip -n; prior G01 through G02-F04 source directories must be
present. From research/reference_models/exp01_g02_f05_r01:

```bash
/usr/bin/python3 -B -W error::ResourceWarning -m unittest -v
echo $?
/usr/bin/python3 -I -S -B -W error::ResourceWarning controller.py --verify-development-only
echo $?
/usr/bin/python3 -I -S -B controller.py
echo $?
```

Expected 29/29 exit 0. Strict integrated invocation: static-extension count
2, corresponding unchanged target hashes, normal staged count 188, runtime
count 178 if unchanged; 8 PROPOSE markers for prefix 0..7, 8 VERIFY-PREFIX
markers for 1..8, final additional prefix 8, observed pidfds exited in each,
eight-scripted-attempts-eight-commits, eight-bound-checkpoints-fresh-final-prefix,
manifest/head/checkpoint/inventory digests, retained byte count below 16 MiB,
external-watchdog-completion, terminal F05-R01 FIXED SYNTHETIC INTEGRATION
PASS; EXP-G03 NOT AUTHORIZED, exit 0. Default CLI exit 2. Session-specific
digests vary. Do not retry an uncertain record, weaken checks or extend
limits in flight. Preserve actual terminal and private evidence.

## Readiness disposition
Local fixed synthetic integration PASS with disclosed harness exceptions;
strict Dell OPEN. RR04 scripted orchestration is improved but actual
learner-conditioned world action/observation dispatcher not implemented;
RR06 multi-record fixed-prefix continuity demonstrated; RR07 session watchdog
and trusted output/attempt bounds demonstrated but outer controller network
confinement, robust whole-tree containment and strict aggregate quota remain
unproven; RR08 retained historical fault evidence and additional synthetic
fault tests, not fully integrated kill/race qualification; RR09 seedless
test context demonstrated, future exact candidate still to bind; RR10
temporary retained evidence only; RR01 exact target assembly and baseline
non-modification verification remain; RR11 candidate limits used, not an
exploration decision. EXP-G02 remains OPEN/HOLD. EXP-G03 NOT AUTHORIZED;
PRQ-10 HOLD-NOT-AUTHORIZED. Next scope review should focus on the actual
bounded world adapter and whole-session containment/retention, not another
general learning-model redesign. No pilot authorization.
