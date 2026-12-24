# EXP-G02-F02 — Bounded Controller–Learner Communication and Protocol Integrity
Version 0.1.0 | 2026-12-24 | Synthetic development only

## Scope and trust boundary
Separate additive directory exp01_g02_f02, with pinned F01-R01 launcher,
its transitive original F01/R01/F03 source pins, and new pinned protocol and
worker. No historical code is replaced. Controller uses system CPython 3.13.5
with -I -S -B; learner is CPython 3.12.16. Same namespace, mount, syscall and
resource configuration as F01. The staged root adds only protocol.py and
substitutes the new fixed probe for probe.py. No environment, journal, action
executor, network endpoint, pilot seed or launch authorization is exposed.

The previous 42 markers are historical evidence, not reproduced in full:
F02 deliberately replaces the stdin-EOF/no-IPC assertion and does not perform
the earlier synthetic model-updating arithmetic test. It reuses all 29
kernel markers and exercises only a pure fixed proposal, independently
checking its exact model fingerprint and all fields. The child additionally
checks unchanged state, namespaces, capabilities, seccomp, private inputs
and FD inventory after the exchange.

## Protocol
- Anonymous stdin/stdout pipes only; stderr is separate and any byte fails the
  exchange. No socket or new syscall permission. Only one request per process.
- Before sending any input, the controller requires the full kernel report and
  an exact READY marker. Invalid, missing, duplicate or excessive evidence fails.
- One ASCII canonical JSON line (max 2048 payload bytes + LF). Exact object
  shape and byte equality reject duplicates, implicit bool/int equality,
  noncanonical or malformed input, extra fields, and unauthorized kinds.
- Session: fresh 256-bit token, separate from seeds. Direction, scope, kind,
  sequence=1 and SHA-256 of canonical request bind the fixed response to the
  exchange. The digest is correlation/integrity evidence, NOT cryptographic
  authentication or proof against a malicious host administrator.
- Controller closes stdin immediately after atomic bounded write. Child must
  observe EOF, exactly one request and schema validity before calling the
  pinned model's pure proposal on one predetermined synthetic observation.
  No model update, experience record, action, environment transition or replay.
- Controller independently computes the exact initial model and expected
  response, including all rational predictions. Any disagreement fails closed.
- Parent reads nonblocking pipes under a 20-second monotonic deadline from
  start of exchange (staging and process creation excluded), 65,536 bytes total
  stdout and 2049-byte line bound. No stderr allowed; require EOF on both output
  channels, no residual bytes, exact single result and exit 0 within deadline.
  No unbounded communicate() or automatic retry.
- On exception or timeout, close descriptors and terminate the outer launcher
  process group if still running, bounded reap (3 seconds); existing bwrap
  --die-with-parent and PID namespace govern the isolated leaf. Cleanup failure
  is HOLD, not a PASS. Target fault tests of actual sandbox process-tree
  termination remain for end-to-end qualification.
- Source and staged inventory rechecked before accepting result. No guarantee
  of independent authenticity against host modification or general adversarial
  ELF/runtime behavior beyond the previous qualified development scope.

## Development evidence
- CPython 3.13.5: 28/28 tests (0.748 s); 3.12.16: 28/28 (0.740 s).
  No skips or reported ResourceWarning.
- Real local anonymous-pipe test doubles cover fragmentation, early response,
  missing readiness/result, wrong session, duplicates, trailing bytes, bad
  stderr, nonzero exit, oversized lines and deadline before readiness, after
  readiness/result and after pipe EOF without exit. These fault fixtures do
  not run the learner and do not test kernel namespace teardown under faults.
- Actual integrated local sandbox run: 29/29 kernel markers, 4/4 controller
  completion markers, fixed model proposal with zero updates, clean EOF/exit.
  Two explicit container-only harness exceptions: substituted local CPython
  3.12 prefix and skipped host system-tool ownership check (mapped UID 65534).
  No modifications to delivered source or syscall/namespace/resource policy.
  Local static-extension count=0 (dynamic objects). Strict local invocation
  correctly HOLD exit 2 on tool ownership. Strict Dell run remains OPEN.
- No connection attempted, no exploration, no pilot. Tests are synthetic.

## Target acceptance
Extract without overwrite; prior F01 and F01-R01 sources must remain present.
From research/reference_models/exp01_g02_f02:

```bash
/usr/bin/python3 -B -W error::ResourceWarning -m unittest -v
echo $?
/usr/bin/python3 -I -S -B -W error::ResourceWarning controller.py --verify-development-only
echo $?
/usr/bin/python3 -I -S -B controller.py
echo $?
```

Expected 28/28, exit 0; target static-extension count 2, same two extension
hashes and runtime-source inventory as F01-R01 if runtime unchanged;
staged inventory differs by design (one added protocol file and replaced
probe; expected count 188 on unchanged Dell runtime); 29 kernel PASS markers
plus 4 communication completion markers, request digest (session-specific),
terminal G02-F02 SYNTHETIC COMMUNICATION PROBE PASS; EXP-G03 NOT AUTHORIZED,
exit 0; direct CLI exit 2. Compare raw evidence, not only exit code.
Unexpected evidence is HOLD. No target test claimed before operator transcript.

## Remaining scope
F02 qualifies only a one-shot fixed proposal transport. It is not a reusable
exploration protocol, a persistent learner service, an authenticated transport
or a journal-to-model commit protocol. F03 must separately bind actual journal
commit evidence and update semantics; F04 must qualify integrated failure and
process-tree termination on target. EXP-G02 OPEN; EXP-G03 NOT AUTHORIZED;
PRQ-10 HOLD-NOT-AUTHORIZED. No baseline edit, pilot seed, Git operation or
operational release.
