# ECA-01 — PRQ-10 Final Pilot Readiness Review and Release Protocol v0.1.0

2026-12-24 · **PREPARED / HOLD — NOT AUTHORIZED FOR PILOT EXECUTION**

A documentary internal engineering review; not an independent operational
or scientific audit. No pilot execution, role appointment, provisioning,
owner release, seed change, resource cap or rule freeze. The explicit
owner approval of PRQ-05 applies only to the 160-assignment seed design.

## 1. Bound baseline and consolidated gates

Main `d3b1fc492e27122760bbd1297a2f50b0da73570d`, tree
`d0bb7392d504e0fa39c1912727a9aa8fb9b28018`, 55 tracked blobs.
[Main CI 51542475183](https://github.com/HenricTBoehm/BabyAI-Research-Lab/actions/runs/51542475183)
completed successfully. PRs #4–#9 merged. PRQ-08 was merged after its draft
review; this does not discharge any operative qualification obligation.

The [machine-readable HOLD register](ECA-01-PRQ-10-Readiness-Register-v0.1.0.json)
pins all 55 blob and raw SHA-256 identities, all ten top-level gates, every
OC01–OC12 and RQ01–RQ07 obligation, and new SQ01–SQ05 and REL01–REL07
obligations. Its dependencies are normative for the proposed workflow,
pending owner/reviewer acceptance. The historical qualification record is
preserved, not rewritten.

| Gate | Consolidated status | Evidence / remaining qualification |
|---|---|---|
| PRQ-01 | PASS-TECHNICAL | Bound baseline regression and ECA-00 reference reproduction; rebind final release candidate |
| PRQ-02 | PASS-TECHNICAL | Common evaluator, policy parity, observation boundary; revalidate exact candidate |
| PRQ-03 | PASS-TECHNICAL | Historical 2,000-step technical runs and exact replay; v2 custody full horizon on target still required |
| PRQ-04 | PASS-TECHNICAL | T13 complete accounting; revalidate exact frozen v2 assignment lifecycle |
| PRQ-05 | FROZEN | Owner decision ECA-01-PRQ05-2026-12-24; roster only, 160 × 2,000, no pilot permission |
| PRQ-06 | PASS-TECHNICAL | Local persistence fail-closed under tested faults; actual target and independent witness not established |
| PRQ-07 | HOLD | PRQ-F01 source-level mitigation; OC01–OC12 all OPEN |
| PRQ-08 | HOLD | Instrumentation technical PASS; RQ01–RQ07 all OPEN |
| PRQ-09 | HOLD | Candidate rules/order and structural importer technically verified; SQ01–SQ05 all OPEN |
| PRQ-10 | HOLD | Protocol prepared only; REL01–REL07 all OPEN |

Five scoped technical PASS, one owner seed freeze, four HOLD. This is not
a six-tenths release score: all prerequisites must be satisfied together.
PRQ-F01 is mitigated in the new source, not closed operationally; F02 is
resolved for the frozen known seed inventory, not for unknown external runs.

Authoritative historical documents:
[initial readiness audit](ECA-01-Pilot-Readiness-Qualification-v0.1.0.md),
[T13](ECA-01-T13-Study-Register-v0.1.0.md),
[F01](ECA-01-Custody-Hardening-PRQ-F01-v0.1.0.md),
[F02](ECA-01-Seed-Namespace-Separation-PRQ-F02-v0.1.0.md),
[PRQ-05](ECA-01-PRQ-05-Seed-Freeze-v2.md),
[PRQ-07](ECA-01-PRQ-07-Offline-Custody-Qualification-Procedure-v0.1.0.md),
[PRQ-08](ECA-01-PRQ-08-Resource-Qualification-v0.1.0.md),
[PRQ-09](ECA-01-PRQ-09-Prospective-Analysis-and-Decision-Rules-v0.1.0.md).

## 2. Sequencing and independent responsibilities

Owner (htb) designates actual operator, custodian, independent operational
reviewer and independent scientific reviewer in a later decision.
No person or access is assigned here. Reviewer roles may be held by the
same independent qualified person only if both competencies, independence
and conflicts are explicitly assessed. Operator cannot administer or
replace the independent witness, trusted execution code or archives; custody
and scientific adjudication are distinct functions. Reviewer must not
self-approve their own operational evidence. Owner approval is necessary,
not a substitute for evidence. Separate scientific protocol approval
(PRQ-09) from authority to begin the pilot (PRQ-10).

1. Confirm baseline/known seed inventory and role/host requirements. After
   separate authorization, qualify independent custody OC01–OC11 on
   sacrificial development artifacts and identify target RQ01.
2. RQ02 uses **OC01–OC11** (not final PRQ-07 PASS). Qualify all eight
   mini-register paths with independent transfer/ACK. RQ03 (after REL02 pins the release candidate) executes two
   full-horizon development-only probes (replicates 1 and 2, eight
   fixture/arm cells each, 16 × 2,000 = 32,000 interactions); preserve
   every attempt. RQ04–RQ06 cover real total peak, archive/shared costs,
   capacity tests and disruptions. No obsolete timing extrapolation,
   local lower-bound peak, same-UID witness or synthetic costs can pass.
3. In parallel SQ01–SQ03 review scientific criteria and schedule without
   pilot data. REL01 prepares and separately reviews prospective
   operational runner, REL02 binds exact candidate runtime and plan.
   Changes affecting prior evidence invalidate implicated gates; repeat
   relevant development-only tests on the final configuration. Do not start
   RQ03 or RQ06 on a provisional operational configuration.
4. RQ07 approves resource measurement boundary and all three positive
   integer caps (machine seconds, retained bytes, aggregate peak bytes)
   plus resource aspects of proposed order/contract. Per-device reserve
   and monitoring remain distinct. OC12 corroborates RQ07 with target
   custody/transfer evidence. **Only then** can full PRQ-07 and PRQ-08
   close independently. This resolves the apparent OC12/RQ02 loop:
   neither gate is waived and RQ02 is a staged custody prerequisite.
5. SQ04 builds final candidate contract from exact plan/source/rules/order
   and all three approved caps; SQ05 independently reviews and explicitly
   freezes the full scientific contract and retains its hash. RQ07 approval
   is not SQ05 scientific approval. No circular dependency on a final
   PRQ-09 approval to collect development-only resource evidence.
6. REL03–REL05: revalidate, rehearse, independently review exact dossier.
   Only eligible for a separately recorded owner decision. REL06/REL07
   require separate release and live prestart verification.

For each obligation the register identifies responsible role, prerequisite
IDs, status and empty evidence/review references. The exact predecessor
graph is acyclic; no obligation may pass while a prerequisite remains
open, failed, stale or uncertain. Rehearsals are development-only and
cannot touch pilot stream or roster. Prior known historical evidence and
seed freeze are never silently superseded.

## 3. PRQ-09 remaining obligations

| ID | Evidence needed |
|---|---|
| SQ01 | Independent interpretation competence, conflicts, task boundaries and no pilot outcome access before freeze |
| SQ02 | Owner + scientific reviewer prospective justification/approval of practical margin (candidate 0.005 nats), 11/20 positive, 0.05 coverage and E0 adverse guard; missingness and descriptive uncertainty rules |
| SQ03 | Prospective serial balanced schedule, relative time and bytes guards (candidate 1.25), full operational cost boundaries |
| SQ04 | Exact contract digest bound to frozen roster, final plan, analysis source/rules/order and three positive approved caps |
| SQ05 | Independent review and explicit owner protocol approval; freeze and independently retain exact contract before start |

No candidate threshold is upgraded to approved. If any value changes,
prospectively version and reverify the analysis implementation; never
select thresholds based on comparative results. Screen is descriptive:
all 160 completed and verified, both E1 B/C contrasts, coverage, E0 guard
and cost criteria; no confirmatory inference, equivalence or superiority
claim from the pilot. Current analysis returns actual HOLD even on
synthetic numeric PASS. Resource measurement importer is not an
authentication mechanism.

## 4. PRQ-10-specific release obligations

| ID | Evidence needed |
|---|---|
| REL01 | Separately approved source proposal for a bounded pilot orchestrator with enforced authorization, exact serial order, complete durable run/start and cost records, independent archive ACK and fail-closed resource checks; negative/replay tests using development data |
| REL02 | Exact release candidate plan/roster/manifest, runtime and target config, pinned custody identities; authenticated virgin-pilot check before activation |
| REL03 | Dossier with all applicable reviewed gates, final source and CI and local regression, versioned artifacts, attestations and independent latest anchors |
| REL04 | Prospective release-denial/failure tests, full rehearsal with non-pilot seeds, finite resource reserves, actual operational handoffs; no pilot enrollment/start in rehearsal |
| REL05 | Independent readiness recommendation bound to dossier hash (eligibility only, no execution authority) |
| REL06 | Separate explicit owner authorization bound to review/dossier and exact version; no implied approval from merge/CI/seed freeze |
| REL07 | Fresh prestart check and controlled activation after authorization; refuse stale/mismatched/revoked release, prior unauthorized start, missing anchors or insufficient capacity |

**Blocking implementation finding:** `SeedSeparatedRegister` inherits
`HardenedRegister.start/run_assignment/finish(completed)`, which explicitly
allow only technical-test plans. PRQ-08 runs development-only; the current
analysis does not authorize anything. The original legacy register accepts
a nonempty approval-reference string as a local condition; low-level
experimental APIs are callable independently. Those are historical
engineering interfaces, not an authenticated operating boundary.
No bypass using legacy registry, direct runner, changed purpose, fake
approval reference or editing a config is legitimate. A future release
candidate must demonstrate that the designated authorized execution path
checks the reviewed release binding (not string presence), state, latest
witness and capacity before first/each start, and that unauthorized
operator access to approved pilot streams/artifacts is prevented within
the reviewed threat model. Protect release verification code and private
authority; code-level conditions are not a security guarantee against
arbitrary local administration. A separate bounded runner proposal,
review, permission qualification and tests are required; this protocol
does not create that runner or relax any existing guard.

## 5. Evidence dossier and final decision

Record each item with ID, exact qualification/source/config/host/storage
identity, expected vs actual observations, timestamp/time zone, performer
and role, evidence location and hash, independent reviewer and signed or
otherwise authenticated decision, open limitations, test status, dependent
items and validity/revocation conditions. Review evidence directly,
including known seed inventory, raw logs, custody attestations, witness
heads, backup/restore, measured aggregate costs/peak and fault outcomes.
Do not place private credentials, actual paths, store IDs, run databases,
signing material or private evidence in GitHub. Reference independently
retained private dossier evidence through approved access. Hashes alone
do not establish authenticity or an independently known latest head.

Final dossier must bind: exact source commit/tree, tested artifact digests
and runtime/container/FS identity, full seed freeze record and historical
exclusions, exact 160 plan and order, all manifests, target host/operator/
custodian/roles, protected witness/archives and genesis identity,
three approved caps and per-device reserve, final scientific contract,
qualified orchestrator version, all gate results and independent signoffs,
no unauthorized pilot activity attestation and current latest heads,
stop/reconciliation and archive/retention policies. Attestation of
no activity is not a proof of absence of unrecorded external experiments.
Before enrollment/start ensure virgin pilot namespace/streams under
independent authority; no pilot stream enrollment now. The reviewed
release candidate uses the frozen seed design unchanged.

Release decision record (future, deliberately unfilled): decision ID and
version; disposition (HOLD or explicit authorization), owner identity and
authenticated decision reference, independently authenticated reviewer
recommendation, UTC/offset timestamp, not-before/expiry (or explicitly
reviewed validity conditions), exact dossier SHA-256, source commit/tree,
plan/roster/contract hashes, approved caps, pinned private custody identity
and approved scope (only this one fixed campaign), revocation authority
and independently retained latest decision reference. Retain the immutable
dossier payload and its hash separately from detached attestations and
decision records (no self-referential signature hash). A new dossier version
requires fresh review and release; a merge, elapsed time or passing test
cannot create authority. If decision authenticity, validity or revocation
status cannot be established at execution time, refuse start. No release
record or usable authorization token is issued here.

Decision states (future workflow, not implemented authorization):
- **HOLD**: missing/stale/uncertain evidence, disagreement, missing role,
  candidate source drift, unavailable witness, missing limits or release.
  FAIL is a tested violation; both block. Do not average or waive.
- **ELIGIBLE-FOR-OWNER-DECISION**: all PRQ01–09 applicable passes/freeze
  and REL01–05 satisfied, evidence independently retained and reviewed.
  Still HOLD for execution, not GO.
- **AUTHORIZED-NOT-STARTED**: explicit later owner decision (REL06)
  and independently authenticated exact binding of dossier, plan,
  contract, source, resource caps, roles and scope. No automatic start.
- **ACTIVATED**: qualified runner with fresh REL07 verification; only
  the exact pilot, 160 named × 2,000, serial order; no substitutions,
  parallelism, silent resume/retry or budget modification. No new
  environment/network/actuator authority.
- **SUSPENDED/REVOKED**: revocation, conflict, identity/version drift,
  interruption, uncertain or missing witness/ACK, invalid evidence,
  resource breach or unauthorized action. Stop before next start or
  at safe transaction boundary, preserve originals and latest heads,
  log actual elapsed/retained costs and terminal or unresolved
  dispositions according to independently reviewed reconciliation.
  No automatic recovery or fabricated receipt. Any resumption needs
  separately reviewed evidence and explicit owner authorization tied
  to original remaining assignments, not a new selected sample.

Before first and each later start verify release validity, exact schedule
and identity, latest trusted head, resource reserve, eligible original
assignment, and no unresolved pending transaction; complete only after
verified replay and independent archive/ACK, retain failed/incomplete
work and all planned denominators. Stop the study on uncertainty rather
than manufacturing cost or result evidence. Final evaluation and
scientific interpretation separately require independently verified
complete reports and frozen PRQ-09; executing an authorized pilot would
not itself authorize scientific claims or a confirmatory study.

## 6. Verification and limitations

Run from the repository root with Python 3.12:

    PYTHONPATH=src python research/qualification/eca01_prq10_verify.py
    PYTHONPATH=src python -m unittest discover -s tests -v

Verifier reads the static HOLD snapshot, checks exact 55 baseline blobs
and SHA-256, reconstructs the bound Git tree, checks complete ordered
gate/obligation identities, all-null operational authority, acyclic
dependencies, frozen roster/inventory/order and candidate rules
consistency. It deliberately **only** verifies this HOLD snapshot and
cannot generate or validate a later authorization. It creates no learner,
plan stream, witness, run, register, archive or release. No claim of
independent authentication or checking external activity; it rejects
structural changes rather than endorsing a modified snapshot. Future
closure needs a new review, not editing this historical snapshot in place.
The verification is tied to the bound source; on a future changed tree,
verify the retained historical baseline separately and qualify the new
version rather than weakening the historical check.

**Final decision: HOLD — no pilot release, no actual role appointments,
no target qualification, no resource caps, no final analysis freeze.**

### Local verification record — 2026-12-24

All 55 baseline files matched the remote Git blob identities; tree
reconstruction and raw SHA-256 verification passed. Static audit:
5 scoped technical PASS, 1 FROZEN, 4 HOLD, all 31 obligations OPEN
(12 OC, 7 RQ, 5 SQ, 7 REL). Exact frozen roster/inventory/order and
candidate rules reproduced. Six new tests passed, including denial of
authority/caps/role mutation, changed design, removed or falsely closed
obligations, cycles and missing dependency links, source content or
inventory/tree tampering. Python 3.12.16: full offline regression 120
discovered, 119 passed and one pre-existing AF_UNIX peer-credential test
skipped because execution sandbox blocks AF_UNIX. Earlier regression
tests use only bounded development fixtures; the six new documentary
tests and verifier execute zero learner interactions. No pilot started
or role/host/caps selected. Scope remains documentary/technical only.
