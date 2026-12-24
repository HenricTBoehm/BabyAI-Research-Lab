# ECA-01 — Pilot Readiness Qualification v0.1.0

2026-12-24 · **HOLD — NOT AUTHORIZED FOR PILOT EXECUTION**

Technical development baseline: PASS within tested scope.
Independent custody, seed segregation, target-host resource qualification,
scientific decision freeze and owner authorization: not passed.

This is an internal engineering/protocol assessment by the development
assistant, not an independent scientific or custody audit. No pilot data,
policy-performance comparisons, tuning, release or effectiveness claim.
The 160 assignments are unexecuted as a comparative campaign.

## 1. Bound evidence

- Repository: BabyAI-Research-Lab.
- Main commit: `bc1a8927dea6c6b2d5462edf19d9796733b50d5c` (PR #4 merged).
- Git tree: `a8030a65e5fe8e63f9f43eda492ef81a72407c04`.
- 30 repository blobs, 29 available local files exactly matched their Git
  identities; remote license retained, not locally reproduced.
- GitHub Actions main push [run 51533322834](https://github.com/HenricTBoehm/BabyAI-Research-Lab/actions/runs/51533322834):
  completed, success.
- CPython 3.12.16; SQLite 3.55.0; local Linux temporary filesystem.
- Regression: 49/49 PASS (15 ECA-00, 20 ECA-01, 14 T13).
- ECA-00 reference seed 42, 1000 interactions per arm: exact reproduction
  of all recorded smoke values and 40 visited pairs for both policies.
- Prospective basis: [preparation](ECA-01-Learning-Progress-Preparation-v0.1.0.md),
  [implementation](ECA-01-Implementation-v0.1.0.md),
  [register](ECA-01-T13-Study-Register-v0.1.0.md),
  [candidate roster](ECA-01-T13-Assignment-Roster.csv).

Reproduction from the bound repository root:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python research/qualification/eca01_readiness_audit.py
```

The audit script creates and deletes temporary development artifacts only.
It never dispatches the comparative roster. Two full-horizon development
runs use the same policy (learning-progress) with distinct non-roster seeds.
Their predictive outcomes are intentionally not reported or compared. It
also challenges the known custody boundary with short non-roster run
histories and a technical register with no learner executions. No actual
candidate register starts were recorded.

## 2. Qualification gates

These readiness IDs organize the existing protocol requirements; they are
not a new externally approved research standard.

| Gate | Requirement | Result | Evidence / qualification |
|---|---|---|---|
| PRQ-01 | Bound source, regression, baseline integrity | PASS | Source identity, CI, 49/49 and ECA-00 exact reference reproduction |
| PRQ-02 | Learner, policy parity, independent common evaluator | PASS | T01–T08, T11–T12; source inspection, analytic oracle; evaluator isolated by interface, not sandboxed |
| PRQ-03 | Full horizon, exact replay, endpoint availability | PASS | 2,000 + 2,000 non-roster technical interactions; all checkpoint identities, CE–entropy=KL, AUC, counts and non-mutating replay verified |
| PRQ-04 | Complete assignment accounting | PASS | T13, exact 160-row roster, lifecycle and denominator; no missing-data imputation |
| PRQ-05 | Seed separation and final roster freeze | HOLD | Four seed values shared by technical plan and candidate roster; no final approval of seed design |
| PRQ-06 | Local persistence fail-closed under tested faults | PASS (bounded) | T10, single-record/DB-only rollback refusal, transaction and acknowledgement faults |
| PRQ-07 | Independently retained custody, anti-rollback and reconciliation | FAIL (qualification) | Coordinated DB+receipt rollback accepted for both run and register; no actual independent archive or reviewed reconciliation |
| PRQ-08 | Target-host capacity and burden measurement | OPEN | Scratch-host measurements only; runtime/overhead not systematically captured per assignment |
| PRQ-09 | Prospective analysis and decision rules | OPEN | Candidate rules below; no agreed practical margin, coverage/burden tolerance, missingness analysis or independent interpretation role |
| PRQ-10 | Explicit pilot approval and operating procedure | OPEN | Candidate has no approval reference; no pilot runner or authorized operating procedure |

Five gates technically PASS, five not passed (one FAIL, one HOLD, three OPEN).
PASS is scoped to the tested properties, not a proof of all possible
faults or security. No aggregate averaging can waive a failed mandatory gate.

## 3. Full-horizon engineering check

| Fixture | Environment seed | Policy seed | Steps | Write wall s | Replay wall s | DB bytes | Receipt bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| E0 | 900000001 | 900000002 | 2000 | 0.487145 | 0.270301 | 1380352 | 164 |
| E1 | 900000003 | 900000004 | 2000 | 0.355108 | 0.211440 | 1024000 | 164 |

Both: checkpoints 0/100/250/500/1000/2000 present; finite metrics,
nonnegative KL (floating tolerance 1e-12), CE minus entropy consistent
with KL, coverage bounded, action/reason counts equal budget, opportunity
denominator correct, exact AUC recomputation, identical replay summary and
unchanged original DB/receipt bytes. No observed performance value was used
to change the learner, roster or proposed decision rules.

Illustrative linear extrapolation (80 runs per fixture at these sampled
sizes/times): 192,374,400 bytes (~183.46 MiB) for DB+receipt originals;
67.38 seconds for initial runs and 38.54 seconds for replay. This is
**not** a capacity guarantee, benchmark comparing arms, worst-case storage,
or target Debian-host estimate. It excludes the ledger, WAL/temp backup,
independent archives, filesystem allocation, orchestration, synchronous
write variability, human review and failure recovery. Scratch free bytes
at check: 5,225,594,880. One observation per fixture; no variance estimate.

Proposed operational qualification on the actual designated host:
measure all required artifact locations, independent archive + restore,
at least one full-horizon non-roster technical run per fixture plus
representative repetition; instrument each assignment's initial write
elapsed time, replay, DB/receipt bytes and archive overhead separately.
Capture hardware/runtime/filesystem identity and free-space checks. A
provisional starting envelope for owner review is 2 GiB free capacity
including archive/transients and 30 min machine-time cap, not an approved
budget or a scientifically justified performance margin. On resource
shortfall, pause at a durable boundary and record incomplete/not-run
status; no silent reduction of interaction budgets or deletion.
The existing runner does not record these timing quantities in its
durable per-run summary; supply an approved orchestration/instrumentation
path before pilot start.

## 4. Finding PRQ-F01 — coordinated rollback (blocking)

Challenge run takes a genuine 8-step snapshot, extends the same run to 12
steps, then restores the earlier DB. With the 12-step receipt retained,
the journal refuses reopen as expected. Restoring the matching 8-step
receipt as well makes the earlier prefix pass: run resumes at the old
valid head. A separately retained later receipt detects the discrepancy.

Challenge register takes its valid initial planned state, records a
not-run terminal disposition, then restores both prior DB and receipt.
The register reopens and reports the formerly planned state. A later
receipt kept outside that restored pair detects the discrepancy.

This reproduces the previously documented threat boundary. It is not a
claim that all arbitrary history edits pass or that the ordinary
single-writer transaction tests failed. The simulated witness was only a
copy on the same host, not independent data custody. A real custodian
must retain immutable or independently access-controlled evidence and
validate monotonic progression against the latest known head. A hash chain
without a trusted head cannot establish history completeness.

Closure criteria:
1. Owner designates independent custodian/store, access boundaries, archive
   identity/retention and an auditable transfer/acknowledgement mechanism.
2. Before execution, independently anchor exact plan hash, roster and
   source/config identities. At minimum anchor every durable register
   transition and per-run start/terminal checkpoint (and periodic
   checkpoints if partial history must be protected); document what prefix
   remains vulnerable between anchors.
3. Before any resume or terminal adjudication, verify the newest anchor,
   count/head and exact artifacts; reject older or conflicting pairs.
   If a later anchor is unavailable or unconfirmed, stop rather than
   silently trusting a self-consistent local pair.
4. Qualify loss of DB, loss of receipt, interrupted archive/acknowledgement,
   rollback of one or both originals, register rollback, whole-run reuse,
   and restore on the actual storage; test both fail-before- and
   fail-after-commit. Separate write integrity from independent anchoring.
5. Freeze a reconciliation procedure: preserve read-only originals/copies
   and known heads, record uncertainty, identify last independently known
   commit, replay in a quarantine copy; independent review and explicit
   authorization for any recovery. Never fabricate a replacement receipt.
   Conflicting or unverifiable runs remain failed/incomplete under their
   original assignments; no silent retry. Preserve old register and
   remediation records rather than overwriting evidence.

## 5. Finding PRQ-F02 — seed namespace overlap (blocking)

The pilot roster contains 160 unique run IDs and 80 distinct seed values
(20 replicates x 2 fixtures x 2 RNG streams). Pairing is coherent across
arms. However, the technical-plan helper uses replicate 0 of the same
seed derivation as the candidate plan, with shorter budgets. Comparing
the design seed sets yields 4 shared values. Previous T13 technical tests
used those miniature assignments. This is not a claim that pilot outcomes
were obtained or used for hyperparameter tuning. It does mean the current
candidate is not completely separated from the technical seed namespace.

Before freeze, propose distinct explicit domains (e.g. development-v2 and
pilot-v2) in seed derivation, retain old roster as a candidate historical
artifact, generate the new prospective roster, verify disjointness against
all known development simulations, verify intra-block pairing and collision
absence, and obtain owner approval. Do not silently reseed the existing
candidate; no actual seed selection or protocol amendment in this audit.

## 6. Prospective analysis and decision sheet — proposal, not frozen

Research target remains common fixed-support expected KL at b=2000.
Propose E1 as the primary diagnostic fixture of learning-progress vs
surprise; E0 as a secondary deterministic engineering/interpretability
fixture. Treat both as exposed synthetic development fixtures, not holdout
evidence. The primary paired contrasts per E1 replicate are
excess(B) - excess(D) and excess(C) - excess(D); positive favors D.
D vs A is descriptive only. Report each seed, mean, median, spread,
positive/tie/negative counts, and the denominator for each contrast.
Checkpoints/AUC, coverage, E1 noise-arm allocation with opportunities,
reason counts and measured operational cost are secondary.
Report uncertainty descriptively, not as evidence of superiority,
equivalence or a confirmatory hypothesis test. Do not pool fixtures
or use interactions as independent samples. No tuning on this roster.

Propose the following conservative development disposition:
- Any missing/unverified assignment or unqualified custody: no favorable
  gate decision, full denominator 20 per fixture/arm retained; show partial
  paired descriptives only as such, never impute zero. Require all 160
  accounted and completed for a favorable pilot recommendation.
- Proceed to *designing* a confirmatory study only if both paired
  primary contrasts favor D by an owner-approved practical margin, benefit
  is sufficiently repeatable across paired replicates, and coverage and
  overhead tolerances are met. Irreducible noise allocation is diagnostic,
  not a failure solely by its magnitude. Record adverse cases.
- If mixed/indistinguishable, or harmful to coverage/overhead, keep OPEN,
  simplify, or stop. No selection of favorable fixture/checkpoint/arm.
- Owner and independent reviewer must fix numerical meaningful margin,
  repeatability criterion, coverage/cost tolerances and missingness rule
  before execution; do not fix them by examining comparative outcomes.
  Example candidate values only for discussion: 0.005 nats absolute
  endpoint difference in **each** paired mean contrast, >half the 20
  paired differences strictly positive in both contrasts, no >5 percentage
  point mean coverage degradation against either control, and no budget
  violation. The margin is an illustrative ~0.5% geometric probability
  factor, not validated as practically meaningful. Alternatives require
  prospective documented agreement. A confirmatory design must separately
  justify sample size, uncertainty method, margins and held-out replication.

Before start, freeze an execution order and timing collection procedure
(e.g. block by fixture/replicate, prespecified arm order variation independent
of outcome), exact source/runtime and artifact manifest, responsible
operator, independent custody/reconciliation reviewer, analysis script/
decision sheet and actual approval reference. An operator reference is
not an authenticated authorization; standalone development CLI is not a
pilot gate-enforcement mechanism.

## 7. Disposition and next gate

**HOLD — GO only for remediation and reassessment. No comparative pilot.**
PRQ-F01 / F02 require closure; PRQ-08/09/10 require actual target-host and
owner/reviewer decisions. No claim that a local control or this report
alone qualifies independent custody. Retain all prior protocol records,
source code and candidate assignments unchanged. Remediation should be a
separate reviewed change, followed by a new bound readiness record. No
external research baseline or HSRT claim changed.
