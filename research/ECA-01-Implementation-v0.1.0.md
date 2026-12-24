# ECA-01 — Python implementation v0.1.0

2026-12-24 · Development candidate · Technical tests PASS, pilot gate OPEN.
Parent: main 3289cc87c344f76157ce771c1e083efbe1d50163.
Protocol: [ECA-01 preparation](ECA-01-Learning-Progress-Preparation-v0.1.0.md).
The preparation document is retained unchanged as a historical proposal.

## Implementation and decisions

The isolated package `babyai.eca01` uses Python 3.12 standard library only.
ECA-00's source, CLI and journal format are unchanged. No migration.
Learner: symmetric unit pseudocounts over the declared observation alphabet,
no acquired counts at birth. Store pre-update probability and surprise,
context-local visit counts, signed two-window improvement and selection reason.
Default m=8, epsilon=0.1. Every action selection sees only observations,
actions and previous acquired experience. UNKNOWN is represented by null.
Four arms: random, least-visited-shared, prediction-error, learning-progress.
The latter three use the same epsilon floor and least-visited warm-up.
Only acknowledged durable events are learned. RNG streams use separately
specified integer seeds (no implicit derivation).

E0 wraps the original simulator: 20 declared outcomes, 40 feasible contexts.
E1 two-channel-v1: one observed bit, initial 0, two actions available at
every step with equal unit cost. Action 0 flips the bit deterministically;
action 1 returns a fresh fair bit independently of the current bit. Four
feasible contexts, both alternatives equally accessible from both states.
Conditional entropies 0 and ln(2), respectively. This is a deliberately
minimal independent synthetic control, not a model of child development.

Evaluator enumerates kernels independently of simulator execution, uses uniform
weights on feasible contexts (including unvisited), reports CE, entropy,
expected KL, coverage, fixed checkpoints 0/100/250/500/1000/2000 and, at 2000,
raw trapezoidal area of excess. At E1 birth CE=ln(2), entropy=excess=ln(2)/2.
At E0 birth CE=excess=ln(20), entropy=0. Evaluation reads the model without
mutating it or RNG; no oracle or environment reference is supplied to learner.
CLI also reports action/reason counts, opportunities per action, mean
prequential loss (null at birth), and final evaluation. No superiority test.

## Running on Linux / POSIX

Use two new, distinct, caller-chosen paths in existing directories. Keep the
receipt independently retained; never reuse it across runs. For example:

```bash
PYTHONPATH=src python -m babyai.eca01 \
  --db runs/eca01-dev.sqlite --receipt runs/eca01-dev.receipt.json \
  --fixture E1 --policy learning-progress \
  --environment-seed 123 --policy-seed 456 --target 20
```

Repeat with the identical configuration and target 25 to resume to 25 total.
Target is bounded to 0..2000, not an additional-step count. This is explicitly
a development command; do not start a comparison campaign yet.
To run tests: `PYTHONPATH=src python -m unittest discover -s tests -v`.

## Persistence contract

SQLite metadata head/count and event insertion share one transaction;
the hash chain starts at the manifest digest. Manifest binds configuration,
fixture/oracle identifiers, exact Python implementation/version and SHA-256
of relevant source files (content identity, not a signed Git revision).
A POSIX advisory lock excludes simultaneous cooperating writers on the same
DB path; direct SQLite edits, noncooperating processes and receipt reuse are
outside the single-writer contract. Receipt is separately atomically replaced
and fsynced after every committed event; SQLite uses synchronous=FULL.
Replay verifies receipt, count, head, chain, full event contents, RNG and
prequential values before continuing. Missing/config-mismatched/altered
histories stop, as do write errors. In-process journal is poisoned after a
write error. A durable DB commit before receipt acknowledgement may leave
the two unequal: stop, preserve both, inspect independently; no automatic
repair, rollback, migration or promotion. Diagnose via read-only copies
(e.g. SQLite SELECT on copies plus receipt JSON). Do not simply regenerate
a receipt. This is not cryptographic attestation, a cross-filesystem atomic
transaction, or protection against coordinated rewriting of both records.
Independent archival receipts, power-loss qualification on target storage,
and an authorized reconciliation procedure remain open.

## Technical verification

CPython 3.12.16; 35/35 local unittest tests passed (15 existing + 20 new).
ECA-00 seed-42 smoke reproduced both previously recorded 1000-step results
exactly. ECA-01 CLI 20→25 resumed; bounded technical smoke only, including
8-step execution of all 8 fixture/arm combinations. No pilot results.

| Protocol ID | Disposition |
|---|---|
| T01–T07 | PASS: explicit prior, windows, policy distinction, invalid configuration, seeded exploration, warm-up, fallback |
| T08 | PASS: prequential values validated, DB + receipt before learn |
| T09 | PASS: 105 steps uninterrupted vs 13→105 exact head and summary; replay rejects rehashed invalid event |
| T10 | PASS for tested cases: tail, internally coordinated truncation, gap, mutation, missing/mismatched receipt, transaction failure, post-commit receipt failure, cooperating writer exclusion |
| T11 | PASS for enumerated support, simulator consistency and parity; independent oracle by construction; not statistical RNG qualification |
| T12 | PASS: read-only evaluation, common cold-start values across arms |
| T13 | OPEN: full prespecified assignment ledger, failed/incomplete terminal dispositions, independent receipt archive and reconciliation qualification required before pilot |
| T14 | PASS: existing 15 tests, exact smoke reproduction |

The 20-seed comparison is NOT run. Before authorizing it, freeze seed list,
budget, identities, decision rules and overhead tolerances; implement the
assignment ledger and qualify independent custody. Runtime and persistence
burden have not been comparatively benchmarked. No adoption, HSRT conformance
or scientific effectiveness claim follows from technical tests.
