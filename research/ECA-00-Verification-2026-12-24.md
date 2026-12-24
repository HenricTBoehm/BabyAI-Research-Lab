# ECA-00 verification — 2026-12-24

Status: technical PASS within the declared development fixture; scientific
effectiveness and stronger custody remain OPEN. This record is a technical
verification, not an independent scientific review or release authorization.

## Bound source

- Repository: BabyAI-Research-Lab
- Main merge commit: `d51b5f5b7e67d917a3c3b529036011c056f11dde`
- Tree: `54df9d123ca269f5b011ac2a63e47a20d9ec5187`
- PR #1 merged; MIT license blob `f996fdd29ae2059a41d47a30e5b62d366d6ef847` unchanged.
- All 14 implemented files matched their remote Git blob identities; no
  unexpected repository files beyond the existing license.
- Main CI: [run 51529600245](https://github.com/HenricTBoehm/BabyAI-Research-Lab/actions/runs/51529600245), success for the bound merge commit.

## Local reproduction

CPython 3.12.16; command `PYTHONPATH=src python -m unittest discover -s tests -v`:
15/15 passed. Fresh local SQLite paths, seed 42, 1,000 total interactions per
policy; no reuse of prior run databases. Reproduced exact Python float values:

| Policy | First 100 | Last 100 | Overall | Pairs |
|---|---:|---:|---:|---:|
| random | 2.2817415555307203 | 0.6681144099178482 | 1.0943479616451666 | 40 |
| least-visited | 2.4775977334593238 | 0.5819687476968476 | 1.118732462803165 | 40 |

These are prequential descriptive losses under policy-specific trajectories.
The previously reported smoke results reproduce; this is not an independent
holdout, comparative superiority or open-ended learning result.

## Additional negative persistence test

In a temporary development database, run random (seed 42) to step 10;
delete only experience row 10 using SQLite; then request total 10 steps.
The runner accepts the remaining valid prefix and regenerates row 10.
Observed: tail deletion replay accepted = True.

Interpretation: replay detects discrepancies within the available sequence;
without an independently retained expected head/length or transaction-bound
terminal record, it cannot distinguish a shortened valid prefix from a legitimate
earlier checkpoint. This is not a claim that arbitrary corruption goes
undetected or that genuine process crashes necessarily cause truncation.

ECA-00 documentation already disclaims tamper resistance; do not extend its
custody claim. The following are prerequisites for comparative data custody:
a transactionally updated expected count/head with validation, externally
retained checkpoint/run receipts for detecting coordinated modification,
explicit failure/unknown dispositions, and source/configuration binding.
A database-local head alone cannot protect against coordinated edits; no
cryptographic attestation is implied. Persist historical runs separately;
do not silently migrate or rewrite ECA-00 state.

## Disposition

ECA-00: PASS for the bounded technical baseline and exact smoke reproduction.
No new release/tag, no changes to source, no independent effectiveness result.
ECA-01 may be prepared as a separate proposal. Its execution and any claim
of learning-progress superiority require separate qualification.
