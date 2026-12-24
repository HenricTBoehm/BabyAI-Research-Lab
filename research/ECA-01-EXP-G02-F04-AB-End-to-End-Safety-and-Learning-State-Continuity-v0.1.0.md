# EXP-G02-F04-A/B — End-to-End Safety and Learning-State Continuity
Version 0.1.0 | 2026-12-24 | Synthetic development only

## Authorization and scope
Owner approved model persistence and exclusively synthetic development
qualification; no network, exploration or pilot. Additive directory
exp01_g02_f04; all previous sources remain unchanged. Exact F03 controller,
checkpoint and fault worker pins; transitive F03/F02/F01/G01 pins remain.
No ECA-01 baseline modification, no seed access, no operational resume path.

## F04-A: actual isolated fault cases
Each uses a new real, closed audited synthetic journal (one predetermined
record), a separate sandbox process and a fixed fault worker. No checkpoint is
published for any fault. This is not a sequence of experiences in one learner.
Existing namespaces, filesystem, seccomp and resource limits are retained.
The five fixed cases and exact expected pre-HOLD phase/reason:
| Case | Phase | Reason |
|---|---|---|
| before-ready | COMMITTED | exchange deadline exceeded |
| after-ready | ISSUED | exchange deadline exceeded |
| after-result | RESULT | exchange deadline exceeded |
| wrong-result | HOLD | response disagreement |
| nonzero | RESULT | child nonzero exit |

The before-ready probe reads/validates the full 29-marker kernel report,
withholds READY, and never sends input. Remaining cases use pinned F02
transport, F03 gate and valid readiness evidence. Shortened fault exchange
deadline 2 seconds (normal B remains 20 s); before/after-result busy waits
are bounded by 5 seconds and immutable CPU cap. No extra syscall enabled.
A valid response without clean EOF and exit does not permit publication.

The host captures actual launcher and descendant process identities from
bounded procfs PPid snapshots (max 32768 processes, max 16 observed tree).
It requires the isolated Python /probe.py leaf with inner NSpid=1 while
alive and captures pidfds; after pinned cleanup, polls every observed pidfd for
exit and requires outer launcher reaped. This tests that those observed
identities exited, not just that a numeric PID disappeared. It is not a
general proof of no orphan on arbitrary hostile hosts: a snapshot may miss
a racing descendant; a pidfd exit signal does not prove all zombies were
reaped. Worker fork remains denied. If observation or cleanup fails, HOLD;
emergency kill of still-observed live pidfds is safety cleanup, never a
qualification PASS. Requires Linux pidfd support and visible procfs process
metadata. No fallback to weaker PID-only evidence.

## F04-B: checkpoint and reconstruction
One further actual fresh journal in a private case directory. Original F03
worker completes normally and its exact response is independently checked.
Only COMPLETE can publish. Canonical full state (9 count/loss cells, 1
step, manifest, head, policy, scope) is reconstructed from the specified
single fixed record and verified against the observed F03 model fingerprint.
The checkpoint also binds the exact journal session/head, two journal file
hashes, request and accepted response hash. The checkpoint is real persisted
content, not just a digest. It does not claim independent custody.

The exclusive 0600 pending file is written with fsync, then linked without
overwrite to the final name, pending name removed, and containing directory
fsync performed. A fresh read-only check requires exact layout, private
regular single-link file, bounded size, caller-held SHA-256 anchor, current
read-only audited journal and exact expected canonical state. Incomplete
layout is HOLD. A crash or error can leave pending or complete-looking
evidence; no automatic recovery or retry, no returned anchor on failure.
A successful publication is followed by explicit synthetic forensic replay:
new in-memory gate, fresh isolated learner process, no writer reopening and
no new record. Recompute from same audited record, compare exact model/response
with the prior checkpoint and re-open checkpoint again; verify journal bytes
unchanged. This is learner-process continuity across termination, not a
qualified independent controller restart or general multi-step replay.
The checkpoint never grants operational authority. Caller-held anchor is
local, not independently maintained latest-head evidence. Serial trust and
storage assumptions unchanged; injected faults are not machine power-loss
or filesystem crash testing. No automatic replay is permitted after HOLD.
All evidence directories are retained under /tmp on success/failure; they
are private synthetic artifacts, not permanent storage or Git material.

## Verification
- 23/23 new tests CPython 3.13.5 (0.159 s); 23/23 CPython 3.12.16 (0.126 s).
  No skips or reported ResourceWarning. Actual journal tests with exact
  fixed-response doubles cover pre-completion refusal, no overwrite,
  missing/wrong anchor, changed bytes even with forged replacement digest,
  missing receipt, pending ambiguity, permissions, symlink, fresh
  replay refusal on failed original, and six publication checkpoint faults.
  Process tests use fixed non-sandbox subprocesses and real pidfds.
- Actual local integrated synthetic run passed all 5 isolated fault scenarios,
  each with expected phase/reason, unchanged journal, no checkpoint and
  observed launcher/leaf pidfds exited. Before-ready validated full kernel
  evidence before timeout. A further normal isolated update and fresh
  isolated reconstruction passed, 29 kernel markers each, identical journal
  and response/model, checkpoint persisted. Seven observed trees in total.
- Local container test harness only: substitute runtime prefix and skip
  system-tool ownership check (container-mapped UID). Same delivered code,
  kernel configuration and source pins otherwise; local static-extension
  count 0. Strict local preflight refuses ownership of bwrap. Actual target
  strict verification remains OPEN. Earlier diagnostic procfs children
  interface was absent locally; replaced with bounded PPid snapshot, then
  reran integrated suite successfully.
- No connection attempt, environment action, exploratory session, pilot,
  independent custody release or seed access.

## Target acceptance
Extract without overwrite; all previous source directories must be present.
From research/reference_models/exp01_g02_f04:

```bash
/usr/bin/python3 -B -W error::ResourceWarning -m unittest -v
echo $?
/usr/bin/python3 -I -S -B -W error::ResourceWarning controller.py --verify-development-only
echo $?
/usr/bin/python3 -I -S -B controller.py
echo $?
```

Expected 23/23 exit 0. Strict integrated invocation: five exact F04-A HOLD
case PASS messages, five no-checkpoint messages, complete-kernel-report
before-withheld-ready marker; seven OBSERVED PROCESS PIDFDS EXITED lines
(at least launcher+leaf in each; counts may vary with bubblewrap topology);
normal B kernel reports twice and exact-bound-result-clean-eof-exit twice;
exclusive checkpoint publication, read-only reopen/fresh isolated
reconstruction, same journal/no new experience; checkpoint, model/response
and journal hashes; terminal G02-F04-A/B SYNTHETIC DEVELOPMENT PROBE PASS;
EXP-G03 NOT AUTHORIZED, exit 0. Static-extension count 2 and same extension
hashes/runtime-source inventory as previously reported on unchanged Dell,
staged count 189 per A and 188 per B. Default invocation exit 2.
Any unexpected failure/outcome is HOLD; do not extend timeouts or weaken
isolation to obtain PASS. Keep transcript and private evidence separately,
do not automatically invoke a second attempt for uncertain journal/ checkpoint.

## Disposition
F04-A/B synthetic development scope PASS locally with disclosed harness
exceptions. Strict target OPEN; EXP-G02 OPEN pending target evidence and
scope review; EXP-G03 NOT AUTHORIZED; PRQ-10 HOLD-NOT-AUTHORIZED.
No empirical learning claim. A separate owner decision is needed for any
actual protected exploration, including environment, session limits,
checkpoint retention/restart policy and independent safeguards.
