# EXP-G02-F05 — Final Protected Exploration Readiness Review
Version 0.1.0 | 2026-12-24

**REVIEW COMPLETE — SYNTHETIC COMPONENT QUALIFICATION PASS — EXPLORATION READINESS HOLD.**

## 1. Owner scope and decision
Current authorization: document F04-A/B target qualification and conduct F05
review; only synthetic tests, no network, exploration or pilot release.
Model persistence was authorized for development. It is not permission to
resume or explore. EXP-G03 NOT AUTHORIZED; ECA-01 PRQ-10 HOLD-NOT-AUTHORIZED.
No pilot seed files read, no change to historical source or freeze, no Git
operation. PRQ-07 independent operative custody and OC01–OC12 unchanged.

The word Final names the review stage, not preordained successful disposition.
A review PASS means the review was completed, not that every readiness gate
passed. Based on actual evidence, EXP-G01 integrated development and EXP-G02
overall readiness cannot close. The tested fixed synthetic pipeline is a
strong reference implementation, not yet an executable protected environment
interaction loop. Do not reinterpret its developmental CLI as a release path.

## 2. Evidence basis
Original EXP-01 preparation and G01 implementation specification;
G01-F01/R01 OS isolation, G01-F02 journal, G01-F03 learner; G02-F01/R01
isolated fixed learner and dependency discovery; G02-F02 bounded communication;
G02-F03 commit-bound one-step probe; G02-F04-A/B safety/persistence and reported
Dell target transcripts. New F04 target report records exact attached evidence.
Earlier target reports are used as reported, not independently re-run on Dell.
Local fresh reconstruction from ten previously supplied ZIPs, exact Python
bytes inventoried (31 files), ZIP CRC and duplicate-path equality checked.
All ten suites separately run on system CPython 3.13.5, -B and
-W error::ResourceWarning: 239/239 PASS, no skips or reported warnings.
The local source SHA inventory and combined regression log are attached.
No kernel sandbox rerun, no environment transition call, no exploration, no
pilot, no network connection during F05 tests. Inventory is not a new
baseline or attestation of Dell checkout; actual target files and raw evidence
retention still need separate verification. The local historical ECA baseline
was not edited and no fresh full ECA baseline comparison is claimed.

| Suite | Tests PASS |
|---|---:|
| G01 guard and static fixture | 22 |
| G01-F01 original isolation contract (historical) | 12 |
| G01-F01-R01 runtime separation | 22 |
| G01-F02 journal | 41 |
| G01-F03 learner | 32 |
| G02-F01 isolated learner contract | 14 |
| G02-F01-R01 dependency discovery | 16 |
| G02-F02 communication | 28 |
| G02-F03 commit-bound learning | 29 |
| G02-F04-A/B safety & checkpoint | 23 |
| Total | 239 |

## 3. Critical structural finding
EXP-W0 exists as a deterministic six-state static candidate (G01 fixture.py),
but G01 deliberately never dispatches its transition kernel. F02 requests a
single pure proposal. F03/F04 accepts one preconstructed commit for
observe/plain/marked, with ordinal 1, initial model and one exact outcome.
This is legitimate synthetic arithmetic evidence, not an actual W0
transition: in W0 observe is a self-loop in every state, so plain cannot
become marked under observe. The test tuple was never claimed to come from W0.
Replacing its outcome or relabeling it as a valid trajectory would invalidate
the meaning of the recorded evidence. F04-B replays only the same one record
in a fresh learner and has no general controller restart API.

There is no integrated component which processes a real W0 observation,
lets the learner choose, validates that exact proposal, applies the candidate
transition, binds actual resulting observation to journal intent, then
releases a subsequent update and repeats within an external budget. G01 guard
is symbolic; later F03/F04 does not connect it to W0. Neither composing
existing scripts nor increasing count/time creates this missing capability.

## 4. Consolidated readiness matrix
PASS means demonstrated in stated scope; PARTIAL means relevant evidence but
missing an acceptance property; OPEN means not demonstrated. All OPEN or
PARTIAL rows marked release blocker must close within the selected candidate
scope before a separate owner decision. No additive software change is made
by this review.

| ID | Gate / evidence | Disposition | Remaining requirement |
|---|---|---|---|
| RR01 | Exact reference source and runtime identity; pins, local inventory, reported target hashes | PARTIAL / blocker | Bind exact assembled candidate tree and runtime on Dell; evidence and separate ECA baseline non-modification check; no new historical freeze |
| RR02 | W0 finite graph and alphabet; G01 structural tests | PASS (static candidate only) | Owner selects exact fixture for prospective candidate under RR01/RR04 |
| RR03 | Learner confinement, namespaces, seccomp, private filesystem, denied sockets/fork, fixed minimal runtime; G01-F01-R01 and G02-F01-R01 target PASS | PASS (fixed child only) | Requalify exact future runner+learner, including whole execution boundary under RR07; current trusted host controller is not itself sandboxed |
| RR04 | Learner-driven world interaction and observation/action causality | OPEN / blocker | Add isolated bounded orchestration; verified actual W0 transition, finite alphabet, hidden state never exposed; synthetic scripted doubles first |
| RR05 | Actual closed journal and commit-before-update, no automatic retry; F03 two target PASS | PASS (one fixed record only) | Bind real world transitions and ordinals in RR04/RR06; uncertainty HOLD |
| RR06 | Sequential state continuity; F04-B one-record checkpoint and replay | PARTIAL / blocker | Qualify bounded multi-record prefix replay, per-step model/journal agreement and no extra record; choose no-resume-on-interruption for first session instead of requiring full restart recovery |
| RR07 | Timing, resource, action and attempt bounds | PARTIAL / blocker | G01 limits symbolic, child limits real, transport deadline excludes journal/staging etc. Enforce external whole-session wall-clock/CPU/output and attempt cap independent of learner; no race to start another step |
| RR08 | Fault handling; F04-A five real faults, 14 observed exited identities, no checkpoint | PASS (five fixed paths) | Requalify selected runner on faults incl. invalid proposal, world/journal mismatch, interrupted step, controller kill, whole execution stop under RR04/RR07; pidfd snapshot not universal orphan proof |
| RR09 | Disjoint assignment/seed and data namespace | PARTIAL / blocker | No pilot seed use; synthetic tokens are identity not RNG. Prefer deterministic seedless first session with no PRNG or numeric seed assignment; prove no pilot input path, separate EXP IDs/stores and explicit no-seed manifest. If seeds required, prior domain reservation and full disjointness evidence needed instead |
| RR10 | Durable checkpoint and evidence retention | PARTIAL / blocker | Private /tmp evidence only, local caller-held anchor, no independent latest-head. Choose protected local retained directory, capacity, manifest, copy verification/closure, retain failures, no auto replay. No claim independent custody; does not waive PRQ-07 |
| RR11 | Prospective session parameters, stopping and observation policy | OPEN / blocker | Exact scope/limits, evidence outputs and stopping conditions selected, tested, owner-reviewed before any real run |
| RR12 | Release governance | PASS (refusal) | Launch CLI exit 2; no G03 authority; cannot be bypassed by component PASS. Separate owner decision only after RR blockers closed |

The gate counts are four full scoped PASS (RR02, RR03, RR05, RR08) plus RR12
release refusal = five, five PARTIAL (RR01, RR06, RR07, RR09, RR10) and two OPEN
(RR04, RR11): seven unresolved entry obligations. The scoped PASS rows do not
waive integrated requalification of the exact future candidate.

## 5. Minimal closure path — not an additional research programme
One additive follow-up candidate: EXP-G02-F05-R01 — Bounded Multi-Step
Integration and Session Qualification. Conceptual next step only; no
implementation or authorization to perform exploration in this F05 review.

A. Freeze a *development candidate* with W0 and existing learner.
   Deterministic, no seeds or random decisions, no pilot access, one bounded
   local simulation. Manifest binds sources, fixture, policy, identity,
   budgets and evidence directory. Keep session IDs distinct from seeds.
B. Build and verify a single controller-side loop with test doubles:
   OBSERVE -> PROPOSE -> VALIDATE -> PREPARE INTENT -> TENTATIVE PURE
   TRANSITION -> COMMIT AND AUDIT -> UPDATE -> VERIFY/CHECKPOINT ->
   NEXT or STOP. Exact state/ordinal/action bindings; no invented
   observation and no implicit correction of learner output. Pending/unknown
   commit preserves prior evidence and stops; no further action. A pure
   tentative world transition is not acknowledged as completed until its
   record and update are confirmed. If journal commits and ACK is lost,
   record remains, no retry or promotion.
C. Multi-record fixed artificial traces test ordinal/head/model predecessor,
   phase failures, budget boundaries and exact reconstruction from
   genesis. Use legal scripted test doubles, not an autonomous learner-world
   interaction. Verify fixture semantics structurally (in particular observe
   self-loop), without an exploratory trajectory. Test controller
   rejection of unrelated/forged observation, invalid action, stale frame,
   missing receipt, rolled-back record, wrong checkpoint and unauthorized
   restart. A failed or partial session is terminal for first release.
D. Externally bound the entire runner boundary (including host-side local
   controller/store operations): immutable no-network/least privilege,
   limits before next action, whole-wall-time watchdog, process group/cgroup
   or demonstrably equivalent bounded containment, private output cap
   across files, termination evidence and no process leakage in target
   negative tests. Current pidfd snapshots do not establish completeness
   in arbitrary races. Do not require hardware power-loss or independent
   controller restart qualification for a one-session, no-resume candidate;
   document those excluded conditions. If a robust stop cannot be enforced,
   HOLD.
E. Evidence: selected private retained storage outside Git, separate
   EXP namespace, sufficient space and fail-closed writes, exact hashes and
   read-only local anchor; no automated replay after faults. Preserve
   incomplete evidence. No claim of independent custody/rollback proof
   against administrator. Keep ECA pilot separate.
F. Requalify exact assembled candidate on Dell under strict runtime,
   compare target source/inventories and report. Close RR01/04/06/07/09/10/11
   on evidence, or return HOLD. No release flag or real run from test path.

## 6. Proposed first protected session (not approved; no values frozen here)
One deterministic seedless W0 session, fresh model prior and fresh EXP ID;
at most 8 attempted interactions and at most 8 completed experiences, no
parallelism, no automatic retry/resume. Candidate whole-session wall limit
120 seconds, learner RAM 128 MiB, total retained output 16 MiB, with
enforceability and host/controller resource budget to be demonstrated and
revised prospectively if necessary. Child CPU/transport limits remain strict;
whole-session limits not implied by them. Controller counts attempts before
dispatch, not just verified commits. Stop at first reached limit, external
owner stop, any unexpected input, invalid proposal, persistence/response
uncertainty, failed update/checkpoint or boundary violation. No second
session without separate decision. Read-only observation of action,
pre/post symbols, model prediction/loss, verified ordinal, record/head and
disposition; no hidden state/transition truth to learner. This number of
steps is a conservative development choice, not a power calculation or
scientific sample. Lack of novelty or learning progress is not a security
fault and must not trigger extra runs. No ECA evidence or policy tuning.

## 7. Final review decision
F05 review COMPLETE; local aggregate synthetic regression PASS. Reported
F04-A/B strict target PASS within its scope. EXP-G01 integrated runner OPEN;
EXP-G02 OPEN/HOLD (seven entry obligations); EXP-G03 NOT AUTHORIZED;
EXP-G04/G05 BLOCKED. PRQ-05 Seed Freeze v2 unchanged, PRQ-07 HOLD,
OC01–OC12 OPEN, PRQ-10 HOLD-NOT-AUTHORIZED. No pilot release. The minimal
next step is explicitly scoped synthetic integration and qualification,
not exploration. No source was modified in this review.
