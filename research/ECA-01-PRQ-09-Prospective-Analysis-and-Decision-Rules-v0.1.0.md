# ECA-01 — PRQ-09 Prospective Analysis and Scientific Decision Rules v0.1.0

2026-12-24 · **REVIEW CANDIDATE — technical verification PASS.**
**PRQ-09 final prospective freeze HOLD. Pilot HOLD.**

Baseline main `b4a556fea130f4ffb9285df9a2562285030af956` (PR #7 merged).
Basis: [preparation](ECA-01-Learning-Progress-Preparation-v0.1.0.md),
[readiness qualification](ECA-01-Pilot-Readiness-Qualification-v0.1.0.md),
[seed namespace v2](ECA-01-Seed-Namespace-Separation-PRQ-F02-v0.1.0.md),
[PRQ-07 offline procedure](ECA-01-PRQ-07-Offline-Custody-Qualification-Procedure-v0.1.0.md).
No pilot start, outcome access, policy ranking, tuning, authority or custody
claim. The 160-row candidate roster remains unchanged. This document fixes
a concrete *proposal* prior to data; owner and independent scientific
reviewer must approve it before any pilot assignment starts. Review
alternatives must be versioned prospectively, not after comparative data.

## 1. Question and experimental unit

Does observed improvement-based exploration (D) preferentially allocate
experience in a way that improves the predictive model at equal budget,
relative to least-visited and surprise-seeking exploration?

| Arm | Policy | Role |
|---|---|---|
| A | random | Descriptive anchor |
| B | least-visited-shared | Primary control |
| C | prediction-error | Primary control |
| D | learning-progress | Candidate |

E1 (two-channel stochastic control) is the primary diagnostic fixture.
E0, a deterministic line-switch fixture, is secondary and has prespecified
harm checks. Both are exposed synthetic fixtures, not independent
held-out evidence. Unit: **paired replicate within fixture**, not individual
interaction, overlapping loss window, checkpoint or pooled fixture. Four
arms share assigned environment and policy seeds in each block (see v2
roster). Realized paths can differ. Twenty paired blocks per fixture,
2 x 20 x 4 = 160 assignments at exactly 2,000 interactions. The pilot is
descriptive design exploration; this number is not a power calculation.

Primary response: common fixed-support expected KL (nats per transition)
at checkpoint b=2000. For a finite declared support C and model predictive
kernel p, evaluate against the independent known oracle q:

    K_{f,r,a} = (1/|C_f|) sum_c KL(q_f(.|c) || p_{f,r,a,2000}(.|c))

Use existing independent uniform-feasible-v1 evaluator; no change to
weights, event budget, model, prior, epsilon, learning window or evaluator.
Do not substitute mean prequential loss on policy-specific trajectories.
Signs are defined so positive improvement favors D:

    Δ_{f,r,B} = K_{f,r,B} - K_{f,r,D}
    Δ_{f,r,C} = K_{f,r,C} - K_{f,r,D}

Compute exact paired differences per replicate and then equal-weight mean
across the 20; do not aggregate samples across fixtures. A vs D is reported
descriptively only; beating random alone cannot pass the scientific screen.
No selection of a favorable checkpoint, seed, control or environment.

## 2. Numerical scientific screen (candidate criteria)

The primary criteria **both** apply to **each** of the two E1 contrasts:

| Rule | Candidate threshold | Direction |
|---|---|---|
| R1 practical benefit | mean Δ >= 0.005 nats | >= |
| R2 repeatability | at least 11 of 20 Δ strictly positive | >= |
| R3 coverage protection | mean coverage(control)-coverage(D) <= 0.05 | <=, both B/C, both E0/E1 |
| R4 E0 adverse transfer guard | mean Δ >= -0.005 nats | >=, both B/C in E0 |

R1 and R2 are conjunctions, not an average of controls. A few large
gains must not compensate for an absence of positive paired differences in
a majority. Ties are exact serialized-value equality and not counted as
positive. R3 is an absolute difference of 5 percentage points, not a
relative 5% drop. No statistical noninferiority claim from R3/R4. R4 is an
additional conservative deterministic-fixture harm guard proposed here;
it does not require E0 superiority. The mean paired difference is compared
to the exact threshold without rounding for display; ties/boundaries
are defined inclusively as above except strict positivity. Arithmetic uses
the exact rational representation of each finite JSON number's canonical
decimal interpretation. Numerical evaluator consistency uses small
documented tolerances (1e-12 absolute for CE/entropy/KL and coverage grid,
1e-12 relative/absolute for AUC); decision thresholds use no tolerance.

Justification for review: 0.005 nats is an illustrative ~0.5% factor in
the exponential of average log score, not a validated application
meaningfulness threshold. 11/20 operationalizes simple majority repeatability,
not a sign-test significance criterion. Five pp and 0.005 nats are
conservative harm tolerances, not empirically justified. These values are
adopted from/extend the readiness proposal without using outcomes. Owner
and independent reviewer must confirm or prospectively revise all margins.
The two E1 contrast majorities need not be the same subset of replicates;
their per-seed patterns are displayed. No p-values, power claim, equivalence,
noninferiority or confirmatory inference.

## 3. Descriptive uncertainty and secondary measures

Report for each fixture x D versus A/B/C:
- 20 named expected replicate slots, both run identities and dispositions,
  difference for verified pairs or null, paired sample n/20.
- mean, median, sample standard deviation (n-1), min/max,
  positive/exact tie/negative counts; leave-one-pair-out range of mean for
  n>=2 as a deterministic fragility diagnostic. Never infer population
  uncertainty or formal confidence from these finite exposed seed blocks.
- full checkpoint trajectories of CE, oracle entropy, expected KL and
  coverage at 0/100/250/500/1000/2000; AUC of excess using prespecified
  trapezoidal area over interaction budget (un-normalized nats*steps).
  Report paired AUC difference control-D, secondary only.
- mean prequential trajectory loss, actual action and reason counts,
  opportunity denominator. E1 stochastic allocation = action 1 count /
  2000 opportunities (both actions always available); show fraction
  per run without equating stochastic attention to failure by itself.
  E0 action counts descriptive.
- actual operational quantities and failure evidence (see section 5).

Preserve adverse individual replicates and E0 results even when E1 passes.
No exploratory trajectory, AUC, noise allocation or A comparison overrides
a primary failure. A passing numerical screen only supports considering
a proposal for future confirmatory design, not adoption or proof of
intrinsic motivation effectiveness. A failing screen is not proof of no
effect; redesign, simplify, or stop as specified before subsequent studies.

## 4. Missingness, integrity and study accounting

All 160 immutable assignments must appear exactly once. A missing row,
duplicate, unassigned run, altered seed/manifest, inconsistent register
anchor/count/disposition, bad receipt digest, nonfinite metric, missing
checkpoint, incorrect budget, incoherent CE/entropy/KL, invalid coverage
or AUC halts analysis as invalid, not silently drops the row.

Planned/started/failed/incomplete/not-run are explicit states; failed or
incomplete may carry inventory/reason but not usable outcome. Report all
denominators and reasons. A comparison can describe available verified
pairs conditional on availability (partial, possible selection bias);
missing pairs null, never zero or reweighted as a complete paired sample.
Even a single missing/unverified assignment anywhere prevents a favorable
scientific screen. No replacement, silent retry, post hoc seed exclusion,
or imputing absent outcomes. Preserve all history and custody records.

Offline evaluator checks structural consistency of input plan, contract,
register report and per-run receipt snapshots, source identities and
numerical identities; it does not open a learner, original journal or
trusted witness. A supplied summary could be fabricated with consistent
metadata, or could be stale; report digest, local hashes and self-reported
identities are **not independently authenticated evidence**. Real analysis
needs separately reviewed latest witness, original data retention,
independent custody/replay, and actual approval. This module cannot
establish those conditions, so it always returns HOLD as the actual
decision, even when synthetic or supplied data meet every numerical test.

## 5. Operational screen (candidate, PRQ-08 interface)

Control runtime/environment, CPU/storage/runtime identity and execution
order. Propose sequential order, no hidden parallelism or reordering.
The [execution-order candidate CSV](ECA-01-PRQ-09-Execution-Order-v0.1.0-CANDIDATE.csv)
lists all 160 positions. Replicates 0..19 in order; alternate E0/E1 first
by replicate parity; rotate A,B,C,D by r mod 4 (E1 offset +2). Each arm
occupies each of the four positions five times per fixture, mitigating
systematic position confounding without result-dependent scheduling. It
does not eliminate hardware drift. Actual start order must be logged
independently, match the prespecified order for a favorable screen, not
inferred from file names or sorted after execution. Record interruption
and dispositions; no retry or ad hoc order change.

Propose relative operational guard: for both controls in both fixtures,
ratio of mean paired machine costs D/control <= 1.25, and ratio of mean
paired retained bytes D/control <= 1.25. Use ratio of means, not mean of
ratios. Bound includes custody overhead. The 25% tolerance is proposed
for review, not validated or derived from target measurements.

Three *additional* absolute resource limits must be set prospectively
through PRQ-08 by owner/reviewer: total machine seconds, total retained
bytes, and aggregate peak occupied bytes across designated study storage.
All are positive integer caps, or all null while unapproved. No default
2 GiB / 30 min is silently adopted. Peak includes simultaneously occupied
space, not a filesystem-specific free-space guarantee. Separate per-device
capacity checks remain required as part of PRQ-08.

Cost capture contract for future approved orchestrator (not implemented
as an operational measurement system here):
- Per completed assignment measure monotonic elapsed write (initial
  execution including per-event custody), completion replay, archive
  elapsed seconds without overlaps/double counting. Size DB+receipt at
  completion and actual retained archive bytes. Preserve additional
  operational overhead in shared machine seconds/retained bytes, and
  actual peak aggregate bytes. Retain all failed/incomplete effort in
  external evidence; current favorable-screen importer only accepts
  costs bound to completed runs, so it cannot hide incomplete work as
  a successful operational assessment.
- Bind costs to exact plan digest, prospective analysis contract digest,
  register head, run ID and completed head, predestined position and
  recorded actual start order, host measurement identity. Retain raw
  timestamps, storage evidence and instrumentation configuration externally
  under qualified custody. The prototype report does not measure runtime
  automatically; operator/custodian must qualify instrumentation and
  independent evidence. Missing measurement, missing limits, zero
  denominator or incomplete inventory => HOLD, not a zero cost.
- Ratios and absolute caps all must pass (<= inclusively). A single
  violation fails the operational screen. Absolute limits are not
  selected after observing comparative costs.

Machine-readable input structure for a future signed-off measurement
export (field names; no actual values or fabricated observations):

```text
plan_sha256, contract_sha256, register_head, measurement_host_id
observed_start_order: array of run IDs in actual chronological start order
shared_machine_seconds, shared_retained_bytes, peak_bytes
runs: [{run_id, run_head, sequence, write_seconds, replay_seconds,
        archive_seconds, db_bytes, receipt_bytes, archive_bytes}, ...]
```

All finite numeric times nonnegative with positive per-run total; byte
sizes positive integers (shared overhead nonnegative). DB/receipt sizes
must match register evidence. Aggregate peak cannot be below retained
inventory when complete. Same host/procedure required; independent
reviewer verifies validity, not merely presence of host label.

## 6. Prospective decisions and approval contract

[Machine-readable rules candidate](ECA-01-PRQ-09-Decision-Rules-v0.1.0-CANDIDATE.json)
and order are reproducible. Analysis module generates a separate
candidate analysis contract bound to exact v2 plan digest, roster,
rules, order, analysis source and prospective resource limits.

```bash
PYTHONPATH=src python -m babyai.eca01_analysis rules
PYTHONPATH=src python -m babyai.eca01_analysis order
PYTHONPATH=src python -m babyai.eca01_analysis contract --plan PLAN.json
# Only once a future approved plan/contract and qualified report exist:
PYTHONPATH=src python -m babyai.eca01_analysis evaluate \
  --plan PLAN.json --contract CONTRACT.json --report REGISTER-REPORT.json \
  --costs QUALIFIED-COST-REPORT.json
```

Contract generation requires prospective full v2 candidate plan, not
operational start. Optional resource params are
`--max-machine-seconds`, `--max-retained-bytes`, `--max-peak-bytes`;
no values selected here. The evaluation call is not a runner, and no
actual report is available. The analysis module detects modified rule
values/contract/source or mismatched plan instead of accommodating them.
No approval references/role identities fabricated in this turn.

Decision logic:
- scientific_screen HOLD if any of 160 not completed; otherwise PASS
  iff all R1-R4 checks true; otherwise FAIL.
- operational_screen HOLD if not all 160 cost rows measured or missing
  limits (unless another tested operational condition fails); otherwise
  PASS if all checks pass; FAIL for complete measurement with violation.
- both PASS => NUMERIC-CONDITIONS-MET-NOT-QUALIFIED, only a conditional
  candidate recommendation for later human review. Otherwise HOLD.
  The actual decision is always HOLD-CANDIDATE-NOT-APPROVED.
- PRQ-09 approval requires prospective owner and independent reviewer
  evaluation of practical margins, guards, order, costs/missingness,
  exact plan/source/contract and interpretation roles. PRQ-05 final
  seed roster freeze, PRQ-07 operative custody, PRQ-08 target resources,
  PRQ-10 actual authorization separately required. Freeze the contract
  hash before first start, independently retain it, and version any
  reviewed changes prior to data. A later confirmatory design requires
  a meaningful endpoint and margin, sample-size justification, inferential
  plan and independent holdout/replication; no such study approved here.

## 7. Technical verification

CPython 3.12.16; `PYTHONPATH=src python -m unittest discover -s tests -v`.
107 discovered, 106 passed, 1 prior AF_UNIX-specific skip (sandbox EPERM).
91 existing tests unchanged (90 passed + skip); 16 new synthetic tests
passed. New tests fabricate arithmetic summary/receipt metadata explicitly
as synthetic, do not instantiate a learner or environment for pilot data,
do not access actual run/custody results. They cover full numeric PASS
without authorization, both contrasts, exact margin inclusive and just
below, majority/ties, coverage boundary/harm, E0 guard, missing outcomes
and full denominator, duplicate/omitted rows, malformed metrics/receipts/
seeds/anchor, cost cap/ratios/order/missingness, contract mutation and
immutable rules, deterministic balanced order and published artifact match.
Older engineering regression tests still execute their bounded technical
fixtures; no 160-assignment comparison occurred.

Raw SHA-256 published candidate artifacts:
- rules JSON `45886f5de45ef3da190ae8e84b74ec8cd54ec200c5c8922abd9f7b58ede81753`
- order CSV `f142ee3d1d143fa11b51394ca9c22e8e5c69a27eaed4ac7055b76333ab9441d6`

**PRQ-09 technical analysis contract and rules verified. Final freeze HOLD.**
No owner or reviewer approval inferred, no actual resource caps chosen,
no custodian selected, no pilot comparative outcomes. All pre-existing
repository files, historical findings and rosters preserved unchanged.
