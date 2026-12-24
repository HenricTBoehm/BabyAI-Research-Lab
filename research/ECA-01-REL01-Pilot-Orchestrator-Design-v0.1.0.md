# ECA-01 — REL01 Pilot Orchestrator Design and Fail-Closed Release Enforcement v0.1.0

2026-12-24 · **Development rehearsal implemented; pilot HARD HOLD.**

Owner requested implementation and verification using development tests only.
No authority, real custodian, independent archive, host qualification,
scientific contract freeze, resource approval or permission to start any
pilot assignment is inferred. This is a staged engineering candidate for
REL01, not completed operative qualification of REL01 or PRQ-10.

Base main `593e4b6f314d0471c6433fc1444d2818610d2772`, tree
`4caa99a0d70410671e323b13b7313c7f40e51250` (59 tracked blobs).
PR #10 is merged. The original seed freeze, PRQ-10 HOLD snapshot and all
existing learner, evaluator, custody, analysis and resource modules remain
byte-for-byte unchanged.

## 1. Execution boundary

The new module `babyai.eca01_orchestrator` exposes:

- `pilot-status`: pure read-only HOLD, independent of supplied release text.
- `pilot`: exits nonzero before reading a plan, contacting a broker, creating
  any directory, enrolling a stream or instantiating a learner. There is
  intentionally **no positive pilot execution branch** in this version,
  even if a caller claims all gates passed or presents an approval string.
- `rehearse`: exact v2 technical-test plan of eight runs (replicate 0,
  two fixtures, four arms, eight events each), dedicated REL01 study ID,
  development-v2 seeds only. Requires explicitly chosen positive integer
  *development* limits; never uses frozen pilot seeds or opens pilot streams.
  Same fixture/arm rotation as the first PRQ-09 block (E0 A/B/C/D,
  E1 C/D/A/B); no arbitrary schedule or external plan accepted by CLI.

The old hardened register retains its hard technical-only guard.
Low-level experimental/legacy modules are not authorization boundaries;
never use them to bypass this module or PRQ-10. No new pilot execution
adapter, signatures, keys, release tokens or credentials are provisioned.
A future separately reviewed implementation must authenticate real,
independently retained owner/reviewer authority and current revocation
status; a local hash, JSON flag or even a fully consistent supplied dossier
is not sufficient. There is no hidden override, simulated release for
pilot, or option to disable the unconditional refusal.

## 2. Bounded control flow

The rehearsal binds exact plan digest, ordered assignment IDs, store/UID,
runtime/Python/SQLite/platform, source digests of the relevant modules,
host label and positive development limits. Reconstruct the binding
from the actual fixed technical plan and compare canonical bytes before
any access to the witness or output root. Validate again at boundaries,
including local bound input files, source/runtime and expected custody
identities. Host label is metadata, not authenticated machine identity.

Require a fresh non-aliased root and virgin control, register, run and
archive streams. Refuse existing root or any previously enrolled stream.
No reuse, silent retry, recovery or concurrent execution. The caller must
use a dedicated single-threaded process and disposable development store.

For each prespecified assignment:

1. Verify prior completed assignments and current planned assignment,
   latest control/register heads, previous archive copies and ACKs,
   previous run anchors, untouched next run/archive stream and local
   resource headroom. Persist anchored start intent; execute register start.
2. Persist confirmed start and write phase intent. Run exactly eight
   environment interactions through the existing guarded register and
   per-event ACK-before-learning journal.
3. Independently of completion, use existing read-only exact replay on a
   temporary SQLite backup; verify original hashes, receipt and latest
   run head. Preserve original bytes.
4. Copy DB and receipt exclusively to local archive; fsync and verify
   bytes; persist verification manifest with hashes, sizes, count/head,
   binding digest, sequence and receipt snapshot. Enrol a separate
   archive-proof witness stream and confirm exact latest state. An
   ACK confirms that the witness anchored this proof hash, **not** that
   an independent remote archive received the files.
5. Only after archive proof ACK, invoke existing terminal completion
   (which performs its own exact read-only replay). Require completion
   evidence matches the archived evidence. Record cost row digest and
   completed register head in anchored orchestration journal.
6. Recheck before any next start. At completion require all eight
   assignments and 64 development interactions verified; persist register
   report and preliminary resource report; anchor completion event bound
   to report digest and recheck all prior archive/run heads.

Control stream uses existing AnchoredJournal for monotone phase evidence.
Its local and witness states must match. Measurement JSONL records start,
phase durations and stop, and cost row digests are bound to control log;
actual cost values remain development diagnostics. Archive proof stream
genesis is the digest of the local verification manifest. No witness
method is extended, and a store ACK is not independent proof of transfer.

A written report is provisional until the exact latest control completion
event binds its digest and a fresh verification confirms all heads and
no unresolved stop/pending state. The returned completion control head
is not embedded in that hashed report (avoid self-reference). If any
subsequent final check fails, the attempt is unresolved, even if a
precompletion report or committed completion marker exists. No recovery
or fabricated receipt; retain records and stop.

## 3. Resource and error policy

Use a sequential lane. Local measurements include write, replay,
archive (including proof acknowledgement), and shared elapsed time.
Terminal register completion uses a second replay; its cost is shared,
not silently discarded. Start/setup/control events and final report
overhead before inventory are shared. The meter starts after preliminary
stream and directory checks; its elapsed values are not a complete
operational cost envelope. The witness store, true transient peak,
external independent archives and final accounting may not be included
in the local resource inventory. The operational PRQ-09 aggregate fields
remain null; sampled logical peak is explicitly a lower bound. No
operational numerical caps are selected here.

Check elapsed, local retained and sampled peak bytes plus filesystem
free-space floor before/after phases and at campaign boundaries. These
are **boundary checks**, not hard realtime/OS quotas, actual distributed
peak measurements, or prevention of an ENOSPC inside a phase. A single
technical run has a hard interaction ceiling of eight. If a phase or
check fails, no next phase/start is authorized. Persist failure locally
where possible; pending/poisoned journal, lost ACK, absent final event
or failure to log requires uncertainty treatment. Do not try to repair
or mutate an uncertain anchored journal. Original assignment remains
started/unresolved if terminal evidence is unavailable, rather than
manufacturing a failed/completed terminal result. Retain all planned
denominators; no replacement/skipping/reordering. Actual independent
archive, qualified monitor, device reserves and recovery authority are
required later.

## 4. Future operational release interface (not enabled)

REL01 operative closure needs source-level implementation and independent
review on the exact candidate of the following additional authority
boundary. This document proposes requirements, not a credential format or
authenticated release implementation.

| Required live check | Required evidence / enforcement |
|---|---|
| PRQ-01–09 and REL01–05 | Exact current reviewed dossier and per-gate evidence, independent recommendation; no missing/stale/uncertain approvals |
| REL06 | Authentic separate owner authorization for exact dossier, plan/roster/order, contract, source/runtime, roles and caps; not-before/expiry/revocation |
| REL07 | Verified real target and independent custody; virgin pilot streams at first activation; latest independently retained register/control/run heads and archive state |
| Every start | Current authenticated release validity, exact next serial assignment (160 × 2,000 only), no unresolved pending/active assignment, enforce cap/device monitoring and budgets |
| Every completion | Exact read-only replay, actual independent archive transfer ACK bound to bytes/count/head; durable register and cost evidence; no unverified completion |
| Failure/revocation | Stop at safe transaction boundary, durable accounting of incomplete work and not-run assignments, retain evidence; only independently reviewed explicit reconciliation can authorize continuation |

Future trusted authority adapters and pilot execution must be separately
implemented, threat-modelled, reviewed and tested on development data.
A genuine release must not be manufactured in tests, and current
pilot refusal must remain until a separate reviewed activation change.
The rehearsal does not prove actual protected source/runtime identity,
role separation, archive independence, wall-time/peak limits, revocation
handling with a real authority, or legacy bypass prevention. In particular
there is no positive-path production authorization test. Do not mark
the historical PRQ-10 REL01 obligation PASS from this result alone.

## 5. Reproduction

Python 3.12; standard library only. From the repository root:

    PYTHONPATH=src python -m babyai.eca01_orchestrator pilot-status
    PYTHONPATH=src python -m unittest discover -s tests -p test_eca01_orchestrator.py -v
    PYTHONPATH=src python -m unittest discover -s tests -v
    PYTHONPATH=src python research/qualification/eca01_prq10_verify.py

Optional explicitly authorized **disposable** development rehearsal with
an existing separate stdio test broker (placeholders, not provisioned):

    PYTHONPATH=src python -m babyai.eca01_orchestrator rehearse \
      --root NEW_PRIVATE_DEV_ROOT --study-id REL01-dev-001 --host-id DEV_HOST \
      --broker DEV_BROKER --store-id DEV_STORE_ID --custodian-uid DEV_UID \
      --max-machine-seconds DEV_SECONDS --max-retained-bytes DEV_BYTES \
      --max-peak-bytes DEV_PEAK_BYTES --min-free-bytes DEV_FREE_BYTES

The test broker may be a same-UID local sacrificial store; it cannot
qualify independent custody. Never point it at pilot or live study
paths or use an unapproved network transport. Actual AF_UNIX/peer
credentials remain PRQ-07 target work; this CLI intentionally only
accepts the stdio development transport.

**Disposition:** engineering development rehearsal PASS when tests pass;
REL01 operative HOLD, PRQ-07/08/09/10 HOLD, PRQ-05 FROZEN unchanged.
No pilot authorization.

### Technical verification, 2026-12-24

All 59 prior files exactly matched the main Git blob inventory. Main
merge CI [51545783563](https://github.com/HenricTBoehm/BabyAI-Research-Lab/actions/runs/51545783563)
completed successfully. Python 3.12.16; ten new tests PASS, including
the full eight-assignment/64-event mini rehearsal, prescribed order and
archive-ACK-before-terminal chronological evidence, exact proof/head
binding, pilot refusal even with fabricated approval, seed/plan/order/
source tamper, in-campaign binding tamper, low free space and byte cap,
write failure, archive tamper, missing ACK and ACK lost after commit
without retry. Negative cases may execute short development attempts;
no pilot learner/streams. Local complete regression: 130 discovered,
129 passed, one pre-existing AF_UNIX sandbox skip. Targeted strengthened
chronology assertions also passed. Witness fixtures for REL01 are
in-process SQLite sacrificial stores under the same UID (not actual
independent custody or actual external archive transfer); original
regression includes subprocess-witness tests. CLI pilot refusal exits
2; read-only PRQ-10 verifier still verifies the exact historical HOLD
record (31 open obligations). No full-horizon target run or production
release authorization tested. No generated artifacts committed.
