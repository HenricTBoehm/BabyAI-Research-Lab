# ECA-01 — PRQ-08 Resource Qualification and Operational Instrumentation v0.1.0

**Disposition:** implementation and local technical verification; target-host qualification **HOLD**.
**Scope:** PRQ-05 Seed Freeze v2 is unchanged (160 × 2,000 = 320,000 planned
interactions); no pilot authorization. PRQ-07 independent operative custody
and OC12 remain open. PRQ-09 remains prospective, with numerical caps unset.
No custodian selection, operational provisioning or scientific inference.

## 1. Measurement contract

Use one serial execution lane. One machine-second means one second of
monotonic elapsed wall time of the designated lane, including synchronous
witness acknowledgements; not CPU seconds. If another host contributes
materially, account for it separately and decide the common resource boundary
before freezing caps. Do not compare asynchronous or concurrent execution with
this serial definition. No learner or evaluator changes.

| Quantity | Definition |
|---|---|
| write_seconds | Open/enrol run journal, execute interactions, durable per-event persistence and witness ACK, closing and final checks |
| replay_seconds | Read-only original verification, SQLite backup, exact replay, anchor checks; mini mode includes register completion |
| archive_seconds | Exclusive byte copies of replay-verified DB and receipt, fsync, source and destination hash/size checks; local archive only |
| db_bytes / receipt_bytes | Byte sizes bound to verified completion evidence |
| archive_bytes | Actual verified retained copy bytes, not compressed-size prediction |
| shared_machine_seconds | All elapsed outside the three phases, including planning, start/register activity, measurement, independent archiving overhead not in a phase, final checks, accounting and failed work; no double counting |
| shared_retained_bytes | Remaining retained evidence, including plans, register, logs, witness and independent custody/export artifacts, sidecars and other necessary evidence |
| peak_bytes | Independently substantiated total peak logical bytes across all declared stores, including transient SQLite backups, sidecars, temporary copies and archive staging; must be at least final retained size |

Local boundary snapshots are only **lower bounds**, not peak certification.
They exclude the broker's external store, inaccessible independent stores,
and the final inventory report itself. Filesystem allocated blocks, free
space, RAM peak, CPU usage, inode capacity and transport latency are separate
operational qualification metrics (OS/site monitoring). Free-space floor
is checked at phase boundaries, not a hard quota or a guarantee against
mid-phase ENOSPC. The local shared elapsed/retained figures are partial
diagnostics, not PRQ-09 total fields.

## 2. Bounded offline runner

Python 3.12, standard library only. Use existing authorized offline custody
transport and an isolated fresh development store; operator must not create
or control the eventual independent custodian. Same-UID stdio is a test
double, not independent custody. Run in a single-threaded dedicated process
on a fresh private qualification root, with scratch replay backups under
that root. Do not point at live study artifacts.

    PYTHONPATH=src python -m babyai.eca01_resources \
      --socket /path/to/authorized-development.sock \
      --store-id STORE_ID --custodian-uid UID \
      --root /path/to/new-prq08-mini --study-id PRQ08-mini-001 \
      --host-id TARGET_HOST_ID --mode mini --target 8 \
      --min-free-bytes APPROVED_DEVELOPMENT_FLOOR

Mini: eight v2 technical T13 assignments, 8 interactions each, all four arms
and both fixtures. Probe: use fresh root and study ID, mode probe, target
2000, replicate 1 (repeat separately with replicate 2). Eight full-horizon
development-only assignments per probe; no pilot namespace or T13 pilot
register. Probe has anchored per-run persistence and exact replay; mini
qualifies register overhead separately. No automatic retries or selection
of successful examples. Probe IDs are separate from v2 pilot assignments.
Development replicates 1–19 are reserved by F02; use 1 and 2 prospectively
for resource sizing, not scientific comparison. Neither mode accepts an
arbitrary roster, user-defined seeds or pilot target plan.

The JSONL records start intent, confirmed start, phase intents, phase
completion/failure, monotonic durations and verified cost rows. Each event
is flushed and fsynced. A final report is exclusive and is written only
after success. On failure stop, preserve root and logs; if the logging
medium itself fails, absence of a terminal event is unresolved evidence.
Never assume a durable event could be written after ENOSPC or power loss.
No automatic repair, deletion or reuse. Local measurement logs are not
independently anchored and do not authenticate themselves.

Archive preserves the exact original DB and receipt after verified replay,
plus an exclusive verification JSON containing hashes, sizes, count, head
and receipt snapshot (metadata accounted as shared bytes);
it does not replace PRQ-07 independent custody or its complete archive/
restore protocol. Retain all original files, witness and register evidence,
sidecars/pending markers and measurement records. The technical runner
does not transfer to an external archive or provide pilot orchestration.

## 3. Prospective target-host qualification procedure

Record hardware/OS/Python/SQLite, filesystems, mount/capacity/inode and free
space, persistence semantics, replay scratch, archive topology, transport,
pinned custody identity, source/plan hashes, host identity, monitoring
method, timestamps, role, artifact hashes and reviewer. No pilot learner,
pilot seed, scientific outcome ranking or modification of frozen design.

| ID | Evidence on actual operational configuration | Status |
|---|---|---|
| RQ01 | Identified host, serial resource boundary, source/environment identity, adequate free disk/inodes/RAM | OPEN |
| RQ02 | PRQ-07 independent custody and archive path qualified; mini complete with all register transitions and transfer/ack timings | OPEN |
| RQ03 | Two fresh full-horizon development probes (16 runs, 32,000 interactions); both fixtures and every arm, all attempts retained; no truncation/retry | OPEN |
| RQ04 | Capture local + independent stores, staging, backup and sidecar upper bound/validated peak measurement; monitor RAM, allocated blocks, latency and resource limits | OPEN |
| RQ05 | Verify archive manifests, receipt/head, transfer and restore to quarantine; account for full shared overhead and failure retention | OPEN |
| RQ06 | On sacrificial artifacts verify insufficient capacity, timeout/unavailability, partial archive and measurement loss stop; retain uncertainty; PRQ-07 reconciliation | OPEN |
| RQ07 | Independent review of measurement boundaries, worst case, budget and reserve; owner-approved positive integer caps, approved schedule/PRQ-09 contract | OPEN |

For planning from valid full-horizon probes, compute per fixture/arm
maxima of measured elapsed and retained bytes across the two repetitions.
Multiply each maximum by 20, sum the eight strata, then add conservative
shared overhead (including projected register/independent archive costs and
measurement/report overhead). Derive peak capacity separately from full
retention plus maximum transient/staging overhead and reserve; assess each
storage location's allocated-block/inode headroom independently. Document
monitor accuracy, variability, uncertainty and reserve justification;
the arithmetic is a sizing estimate, not a proof of a worst-case bound.
No numeric cap proposed from short tests, and no arbitrary safety factor
or extrapolation from obsolete non-custodied timings. Review failed or
incomplete probes before new work; changes require fresh qualification.

## 4. PRQ-09 interface and negative conditions

The row schema is compatible with PRQ-09. The validator
`validated_cost_envelope` verifies the actual plan, analysis contract,
register report and per-run head/assignment/bytes/sequence matching,
nonnegative timings, start-order identity and aggregate peak ≥ retained.
It requires an explicit external peak-evidence reference; it does not
authenticate that reference or the claimed measurements. A valid envelope
is not itself an authorization or a favorable result. Actual chronological
confirmed starts must be recorded before subsequent starts, and costs of
failed/incomplete runs go in the shared accounting; do not fabricate
completed rows. PRQ-09 separately checks full roster completeness,
prespecified order and the three frozen caps before a favorable screen.
The development-only inventory intentionally leaves operational peak and
shared totals null. Do not import it as pilot cost evidence.

**Closure:** RQ01–RQ07 must all pass, PRQ-07 OC12 corroborated, independent
review and owner approval of caps documented. Missing or uncertain evidence
is HOLD, not PASS; exceedance of approved caps is not a reason to alter the
design, omit rows or quietly restart. Pilot gate remains HOLD.

## 5. Local technical verification (2026-12-24)

Base: `199805c4e5d4ebdc56d189dc8771dd18c19c9690` (includes PRQ-05 freeze).
Python 3.12.16; offline suite: 114 discovered, 113 passed, one pre-existing
AF_UNIX peer-credential test skipped because the execution sandbox blocks
AF_UNIX. Seven new resource tests passed, including eight mini assignments
(64 development interactions), eight two-step probe assignments (16
development interactions), seed/horizon bounds, non-overwriting archives
and tamper detection, symlink rejection, insufficient-space stop,
PRQ-09 synthetic envelope matching and rejection of invalid peak, host,
order, artifact bytes and technical plan as pilot evidence. The 2,000-step
probe design was verified structurally, **not executed at full horizon**.
Same-UID subprocess witness in disposable test directories only. No
pilot interactions, no retained test databases in Git, no target-host cap
or operational authority. Technical PASS; RQ01–RQ07 OPEN.
