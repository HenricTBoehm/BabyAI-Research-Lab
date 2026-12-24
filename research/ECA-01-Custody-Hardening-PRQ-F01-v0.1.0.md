# ECA-01 — Custody Hardening (PRQ-F01) v0.1.0

2026-12-24 · **Technical remediation PASS within tested threat model.**
**PRQ-07 operational custody qualification: HOLD. Pilot: HOLD.**

Baseline main `bc1a8927dea6c6b2d5462edf19d9796733b50d5c` (T13 merged).
Finding: [PRQ-F01, readiness report in PR #5](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/6d806ce987d3b7706279d89e420ee98e794ca111/research/ECA-01-Pilot-Readiness-Qualification-v0.1.0.md).
PR #5 was still open when this separate change was prepared. No historical
source, candidate roster, manifest, reference results or qualification report
modified. New adapter is opt-in and technical-only; historical CLI remains
available for reproducing the old development baseline, not a pilot path.

## 1. Design and trust boundary

A custodian-operated append-only SQLite witness stores the exact latest
(config digest, count, head) for each stable stream. Separate stream IDs
bind the study register and each run to the study/run identity. The hardened
plan binds the exact registry, learner sources/runtime, custody module
source hashes, custodian store ID and UID; each run manifest includes its
unique stream. The anchored genesis is the manifest digest at count 0.
The witness transaction commits metadata and an anchor-history row together
using synchronous=FULL. Anchor rows form a separate hash chain bound to
store ID and stream, with compare-and-swap on the exact prior state.
No reset, overwrite, downgrade, generic SQL, or historical enrollment
operation is exposed by the witness protocol. A complete custodian-side
audit checks the anchor chain, metadata and terminal count.

Two local offline transports:

- Linux AF_UNIX socket, peer UID checked in both directions via SO_PEERCRED,
  plus pinned store ID; custodian configures private DB directory, socket
  directory/group permission and separate account. No external network.
- Fixed standard-input/output broker executable, one new process per
  request. Its reported UID and store ID are checked, **not** authenticated
  peer credentials. The trust boundary requires a separately approved,
  non-operator-writable OS invocation mechanism which actually executes the
  fixed broker as custodian with access only to its private store. The
  same-UID local broker tests do not establish that boundary.

Operator must not be able to write/replace/restore the custodian store,
service code, broker or trust configuration. Provision and authenticate
store ID, service identity, UID, stream and migration policy independently
before execution. A UUID or file path is not a signature. A malicious
authorized operator could submit an arbitrary forward head (denial of
service or fabricated future evidence); the witness enforces monotonicity,
not independent verification of event semantics. Local deterministic
replay checks semantics. It cannot detect rollback of the trusted witness
itself to the same historical identity together with both originals;
this limitation was explicitly tested. Protect, retain and independently
back up the witness, and qualify continuity of its latest known head.
Anchors are not backups of the underlying experiences.

## 2. Transaction protocol

Fresh create: require no local DB/receipt/pending, no anchor for the stream;
durably write pending genesis marker, enroll genesis at witness, create
local journal, read back exact equality, then clear marker. No automatic
re-enrollment or adoption of existing histories. Failed enrollment/creation
requires review; never reconstruct a receipt.

Each event (experience or register transition):

1. Acquire custody lock and local cooperating writer lock; verify local
   journal, receipt and latest pinned witness state on open.
2. Before append, check exact current anchor; persist and fsync a pending
   marker containing stream, prior and intended next state.
3. Commit original local DB + receipt using the original Journal protocol.
4. Custodian compare-and-swap advances exactly one count under unchanged
   configuration; durable witness transaction completes before response.
5. Check acknowledgement and read back equality with latest witness;
   remove pending marker and fsync directory.
6. Only then return acknowledgement. Learner update/register state transition
   proceeds **after** custody acknowledgement.

If any operation fails, the current adapter is poisoned; no further
append or favorable report. On reopen, pending marker, missing artifact,
missing witness, identity/config mismatch, or divergent heads stop the
operation. If acknowledgement is lost after both stores commit, matching
heads do not override the pending marker. No distributed atomic commitment
is claimed: uncertainty is durable and blocks progress. Direct filesystem
manipulation during a live cooperating writer is outside the lock model;
the custodian and the OS must enforce permissions.

Register start requires an unenrolled run stream; run genesis and manifest
bind exact assignment, not just seed/config. Complete classification
requires exact assigned target, no pending marker, latest external anchor,
read-only SQLite backup and exact replay, plus source artifact byte
identities before/after. The terminal register event itself is witnessed.
Partial/failed/unstarted dispositions stay explicit; unverified outcomes
are not silently completed. Status returns the current register anchor;
it is not a fresh audit of every previously completed artifact.

## 3. Technical verification

CPython 3.12.16; command:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

76 tests discovered: **75 passed, 1 skipped** (49 existing unchanged,
27 new: 26 passed and one conditional AF_UNIX test skipped because the
execution sandbox rejects socket creation with EPERM). The core suite uses
a real separately spawned stdio broker process and distinct temporary
custodian/operator directories under the same OS UID. This is a functional
simulation, not independent account or storage qualification.

| Check | Result in tested scope |
|---|---|
| DB-only / receipt-only rollback | Rejected |
| Coordinated DB+receipt run rollback, witness retained | Rejected |
| Coordinated DB+receipt register rollback, witness retained | Rejected |
| Wrong witness ID/UID, missing/replaced store, missing stream | Rejected |
| Duplicate genesis, stale compare-and-swap, skipped count | Rejected |
| Broken witness tail / changed configuration | Rejected |
| Two cooperating writers | Rejected |
| Failure before local commit, receipt failure after DB commit | Durable pending; stop |
| Local commit before witness failure | Durable pending; stop |
| Witness commit followed by lost acknowledgement | Even equal heads plus pending stop |
| Genesis acknowledgement loss, missing local pair | No silent recreation |
| Existing anchor before start, reuse across studies | Rejected |
| Exact replay / original artifact bytes before and after completion | PASS |
| Witness acknowledgement before learner update | PASS |
| Standalone legacy vs hardened evaluation, same new technical seeds | Exact summary match except manifest/head |
| Candidate plan (160 assignments), actual pilot start | Blocked |
| Custody-side full history audit after broker restart | PASS |
| Roll back DB + receipt + trusted witness itself | Accepted: explicit residual threat, NOT protected |

The CLI was also exercised through plan -> init -> start -> run (8
interactions) -> completed; one technical completion, seven planned, run
anchor count 8 and register anchor count 2; custodian audit succeeded.
No 2,000-step comparative runs, no pilot starts. Hardened miniature
technical seeds use a distinct domain and do not overlap the historical
candidate roster. PRQ-F02 as a whole remains open; no pilot reseeding.

## 4. Operating interface (technical testing only)

Use Python 3.12 on Linux/POSIX. First, a custodian (not the operator) creates
a fresh protected store. Store parent exists, owner-only permissions and
backup/retention agreed beforehand; never point the init command at an
existing store.

```bash
PYTHONPATH=src python -m babyai.eca01_custody init --store CUSTODIAN/witness.sqlite
```

Independently transfer the printed store ID and custodian UID. With a
custodian-controlled socket directory and operator group access:

```bash
PYTHONPATH=src python -m babyai.eca01_custody serve \
  --store CUSTODIAN/witness.sqlite --socket SOCKET/eca01.sock \
  --operator-uid OPERATOR_UID
```

The stdio alternative is a custodian-configured fixed broker that invokes
`python -m babyai.eca01_custody request --store CUSTODIAN/witness.sqlite`
under the approved account. It must not be a generic operator shell with
arbitrary custodian privileges. Use `--broker /fixed/approved/broker` instead
of `--socket SOCKET/eca01.sock` below. Same-account subprocess is suitable
only for technical smoke tests.

```bash
PYTHONPATH=src python -m babyai.eca01_hardened \
  --socket SOCKET/eca01.sock --store-id PINNED_ID --custodian-uid CUSTODIAN_UID \
  plan --study-id custody-dev --technical > plan.json
```

All subsequent commands share those three connection arguments and
`--plan plan.json --db register.sqlite --receipt register.json` after
the subcommand. Use fresh local paths:

- `init` enrolls the plan/register genesis.
- `status` checks the latest register anchor and reports all assignments.
- `start --run-id custody-dev-r00-E0-random --artifacts EXISTING_RUN_DIR`
  records and anchors start.
- `run --run-id custody-dev-r00-E0-random --target 8 --create` enrolls and runs
  the new 8-step technical assignment. For a partially completed acknowledged
  run use the same command without --create and a later total target.
- `finish --run-id custody-dev-r00-E0-random --state completed --artifacts EXISTING_RUN_DIR`
  verifies and anchors terminal disposition.

Without --technical the plan is the 160-assignment candidate design;
the hardened execution interface rejects its start regardless of an
operator-supplied reference until a separate reviewed implementation
authorizes pilot execution. The old development CLI is not a security
boundary and must not be used for pilot work.

## 5. Reconciliation and target-host closure

Stop all activity with conflicting or pending state. Preserve original
SQLite files (including appropriate WAL/sidecars), local receipt, pending
marker, independent witness, plan, logs and separately retained anchors.
Take immutable evidence copies using storage-specific procedure; don't
overwrite or delete either original. Run read-only triage on quiescent
originals or evidence copies:

```bash
PYTHONPATH=src python -m babyai.eca01_hardened \
  --socket SOCKET/eca01.sock --store-id PINNED_ID --custodian-uid CUSTODIAN_UID \
  diagnose --db RUN.sqlite --receipt RUN.json --stream run:RUN_ID
```

Triage reports local/remote heads, pending marker, inventory digests and
uncertainty; matching heads alone do not qualify replay or authenticity.
For full witness history inspection, the custodian runs
`python -m babyai.eca01_custody audit --store CUSTODIAN/witness.sqlite --stream STREAM`.
No mutation or auto-repair command is provided. Independent reviewer must
identify latest trusted anchor, compare original evidence, validate chain
and reproduce in quarantine; approve documented recovery disposition or
retain failed/incomplete under original assignment with separately reviewed
remediation record. Do not remove pending marker to force execution.
Actual recovery of a blocked register is not automated; a future approved
reconciliation implementation/procedure must be qualified on target storage.

Remaining PRQ-07 closure conditions:
- Designate genuinely independent custodian/store, approve pinned identity
  and least-privilege transport, external archive/backup and retention.
- Demonstrate operator cannot modify or restore witness store, broker
  or identity configuration; qualify service failover and anchor continuity.
- Back up original completed artifacts and appropriate interim snapshots
  to custodian-approved storage; qualify restore and power-loss/ack faults
  on the actual Debian host. Functional temporary tests are not physical
  power-loss verification.
- Independent reviewer approve reconciliation, separation of duties and
  audit restoration; benchmark whole path, including every-event anchor,
  before setting the pilot resource envelope. Stdio launches multiple
  subprocess calls per event, so prior 67-second illustrative pilot
  extrapolation is no longer applicable.

Technical PRQ-F01 anti-rollback mechanism is implemented and verified for
the retained trusted witness threat model. Actual independent operational
custody, PRQ-F02 final pilot namespace, PRQ-08/09/10 and pilot authorization
remain HOLD/OPEN. No automatic promotion.
