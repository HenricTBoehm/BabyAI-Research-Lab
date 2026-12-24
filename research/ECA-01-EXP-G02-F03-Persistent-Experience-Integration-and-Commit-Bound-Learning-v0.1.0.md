# EXP-G02-F03 — Persistent Experience Integration and Commit-Bound Learning
Version 0.1.0 | 2026-12-24 | Synthetic development only

## Scope and design
Additive reference directory exp01_g02_f03. No historical file changed.
Exact source pins include the G02-F02 controller, G01-F02 journal, new
protocol and worker; transitive F02/F01-R01/F01/G01-R01/F03 pins retained.
Reuse the existing F02 anonymous-pipe exchange with its unchanged kernel
command, seccomp, resource limits, 20 s monotonic exchange deadline, 2048-byte
payload bound, stdout cap and EOF/exit verification. The existing F02 READY
marker is the transport delimiter, not authorization.

The controller owns a real SQLite journal and detached receipt; the child has
no SQLite, host journal, filesystem paths to evidence, environment or action
executor. A new random transport token is not a pilot seed. A distinct
synthetic journal session derives from its first 160 bits, within the historical
journal namespace and length rule. The only allowable record is predetermined:
ordinal 1, action observe, before plain, after marked. These are synthetic
constants; no action is dispatched and no observation is sampled. Independent
canonical calculations derive the manifest, genesis, intent and record head.
The child receives a bounded content-bound commit frame, not a proof of
physical durability; the trusted host controller is responsible for read-only
auditing. Neither a hash nor an ACK constitutes independent custody.

## Commit-before-send protocol
1. Strict runtime/tool preflight and pinned staging.
2. Exclusive fresh 0700 private directory in /tmp, outside the sandbox.
   Actual historical SyntheticJournal.create, prepare, confirm and close.
   The original journal uses SQLite synchronous EXTRA and its detached
   receipt fsync/finalization protocol. A returned receipt alone is not enough.
3. Reopen through historical read-only audit; require no pending intent,
   exact anchor, exactly one verified receipt and byte-identical detached
   payload. Compare expected receipt and actual return; record the DB and
   receipt SHA-256. No open writer during communication.
4. CommitGate permits request construction only in COMMITTED; the F02
   readiness validator calls authorize_send immediately before its only
   write. Re-audit actual bytes and expected anchor at that point. No
   request reaches the child on a failed readiness audit.
5. The child checks the fixed scope, request identity, ordinal and content,
   recomputes initial state, checks pure deterministic proposal observe,
   and calls the pinned learner once with the exact synthetic committed
   frame. Independent arithmetic: counts (1,1,1) -> (1,2,1) for the first
   cell; Brier 2/3 computed pre-update; prediction (1/3,1/3,1/3) ->
   (1/4,1/2,1/4); other cells unchanged; learning-progress 0 for insufficient
   history. Exact initial/final model fingerprints. No long-term model
   checkpoint or reusable learner service.
6. Controller accepts only the exact independently computed response including
   session, sequence, request digest, model/head binding and result. Re-audit
   journal again before accepting response; require clean EOF and exit 0;
   recheck source and staged inventories and actual journal before COMPLETE.
   The update is ephemeral inside the child. No accepted/persisted model
   update, no external action and no automatic replay if ACK is lost.

State progression NEW -> COMMITTING -> COMMITTED -> ISSUED -> RESULT ->
COMPLETE; any attempted transition failure -> HOLD, no resend or writer
reopen. An interrupted or uncertain commit is HOLD even if later readable
evidence happens to be complete. An interrupted response may leave the
durable synthetic record but does not establish a successful model update.

The private evidence directory is intentionally retained on success or HOLD
for forensic inspection. Its path, local session, record head, two file
hashes, request/frame/model digests and inventories are printed on success.
It is temporary-system storage and may be removed by host cleanup; copy to
an approved private evidence location if retaining long term. This is not a
custodian, production journal, recovery mechanism or a persistent learned-model
checkpoint. Do not copy it into Git. Stage files are temporary and removed.
The trust assumptions remain serial single-owner local development with no
host administrator adversary or concurrent writer; no machine-crash or
power-loss qualification. The F02 deadline covers transport from exchange
start, not journal creation/commit or staging. The in-process audit invoked
during readiness is synchronously executed; no hard real-time bound on a
blocking storage operation. Process-tree termination under actual sandbox
faults remains F04.

## Development evidence
- CPython 3.13.5: 29/29 tests (0.371 s); CPython 3.12.16: 29/29 (0.345 s).
  No skips or reported ResourceWarning.
- Real journal tests: failed/ambiguous commit at nine checkpoint boundaries,
  forged return, lost return after finalized commit, missing/tampered
  receipt, rollback to genesis, premature response, duplicate issue/commit.
  Gate HOLD; no automatic redo. Tests of real anonymous pipes with fixed
  synthetic subprocess doubles include mutation at READY (no parent write),
  absent receipt, wrong result, nonzero exit and result timeout. These doubles
  are not the sandbox child. Existing G02-F02 28/28 and G01-F02 41/41 on
  3.13.5; default CLI and wrong controller runtime exit 2.
- Actual integrated local run: real journal/receipt, 29/29 kernel markers
  and 6/6 controller completion markers; exact one-step model, unchanged
  journal and staged inventories, success. Container-only test harness
  substituted local 3.12 prefix and skipped host system-tool ownership check
  (system tools mapped to non-root UID). No changes in shipped implementation,
  namespace/syscall/resource policy. Local static-extension count=0; strict
  local CLI correctly refused due to bwrap ownership. Strict Dell target
  qualification remains OPEN. Retained local evidence was synthetic.
- No network connection, exploration or pilot; no baseline alteration.

## Target acceptance
Extract with unzip -n; G01-F02, G01-F03, G01-F01-R01, G02-F01, G02-F01-R01
and G02-F02 prior source directories must be present. From
research/reference_models/exp01_g02_f03:

```bash
/usr/bin/python3 -B -W error::ResourceWarning -m unittest -v
echo $?
/usr/bin/python3 -I -S -B -W error::ResourceWarning controller.py --verify-development-only
echo $?
/usr/bin/python3 -I -S -B controller.py
echo $?
```

Expected 29/29 exit 0; strict sandbox run with static-extension count 2 and
unchanged two extension hashes and runtime-source inventory on the unchanged
Dell. Expected staged count 188, new digest. 29 kernel markers plus six
completion markers, actual private evidence directory, record/head and file
hashes, request/response/model hashes and terminal G02-F03 SYNTHETIC
COMMIT-BOUND LEARNING PROBE PASS; EXP-G03 NOT AUTHORIZED, exit 0.
Session-specific hashes vary. Default invocation exit 2. Any unexpected result
is HOLD; do not retry an uncertain record, reconstruct missing data, or
weaken the boundary. Record transcript and evidence separately.

## Release boundary
F03 is a fixed one-step synthetic development qualification, not an
exploratory learning experiment, production model persistence or scientific
result. F04 must qualify integrated failure paths, sandbox process termination
and scope limits before any separate exploration decision. EXP-G02 OPEN;
EXP-G03 NOT AUTHORIZED; PRQ-10 HOLD-NOT-AUTHORIZED.
