# ECA-01 — T13 complete study register v0.1.0

2026-12-24 · Decision: technical assignment accounting PASS; independent
custody qualification and pilot authorization OPEN. No comparative pilot runs.

Parent baseline: main c25d4dd00f024917f102447551fd073660df039d (PR #3).
The ECA-01 preparation and implementation records remain unchanged historical
documents. This supersedes their T13 implementation status only.

## Candidate roster

[ECA-01-T13-Assignment-Roster.csv](ECA-01-T13-Assignment-Roster.csv) is the
prespecified **design-only** roster, not recorded outcomes. Study identifier
ECA01-pilot-candidate, 20 integer replicate identifiers (0..19), two fixtures,
four arms, 2,000 total interactions per assignment: 160 runs, 320,000
interactions. All rows begin planned; this is not a study approval.

Each fixture/replicate shares the environmental and policy seeds across
the four arms. Streams are separately derived from the first 64 bits of
SHA-256 of the canonical JSON array [schema, stream, fixture, replicate].
Pairing controls seed assignment, not realized trajectories. The choices
of fixed seed list and pairing scheme are development design decisions;
confirm before pilot approval, not after observing comparative outcomes.
Defaults m=8 and epsilon=.1, frozen evaluators/checkpoints and exact source
and Python runtime identities are bound to each assignment.

## Register and state contract

The isolated `babyai.eca01_registry` module does not change any original
ECA-00 / ECA-01 source file or previously formed source manifests. It is
a manual accounting interface, not a bulk execution engine. The plan includes
a study ID, all assignments, their manifests, the registry code digest,
and an optional external approval reference. Plan regeneration under a
changed source or Python version fails validation. Run IDs and fixed
artifact filenames incorporate study ID, replicate, fixture and arm.
Use a separate fresh artifact directory for each study.

| State | Meaning |
|---|---|
| planned | Assigned, not started |
| started | Start recorded before artifacts exist, no terminal disposition yet |
| completed | Exact assigned budget, source/configuration and replay verified |
| failed | Explicit failure reason, artifact evidence inventory or uncertainty |
| incomplete | Explicit early-stop/unknown completion reason and inventory |
| not-run | Explicit reason for not starting |

Allowed transitions: planned -> started -> completed/failed/incomplete;
planned -> not-run. One terminal disposition per assignment; no silent
retry, replacement, deletion or promotion. Any new attempt belongs to a
separately approved design/register. A crash may leave started pending
manual disposition; it is not automatically silently classified.
The full report contains every assignment, state, reason, artifact-root
binding and available evidence. It separately reports terminally accounted
versus successfully completed. Failed/incomplete outcomes do not acquire
invented counts, zero-filled metrics or comparative estimates.

The register uses its own SQLite transaction-bound hash chain and separate
receipt via the existing Journal. Receipt snapshots for completed runs,
file identities and replayed summary are bound into the ledger. For
failed/incomplete runs it retains available receipt bytes and file digests,
or an explicit inventory error if storage cannot be read. An active
cooperating writer prevents terminal registration. For completed runs the
source SQLite database is opened read-only, backed up to a temporary
database, and replayed to the strictly checked already-completed budget;
no original experience is added or modified. A wrong configuration, missing
or altered receipt, partial budget or replay divergence cannot be completed.
No automatic recovery of a receipt mismatch.

The approval reference is an operator-supplied reference, not a digital
signature or independent approval verification. Without one pilot starts
through this register are refused; the existing standalone ECA-01
development command remains available. The register does not technically
prevent an operator from running that command outside the register or
copying matching histories after a registered start. Do not equate
procedural compliance with cryptographic proof. No authenticated timestamp,
independent archival authority, power-loss qualification or audited
reconciliation procedure is implemented. Receipt snapshots inside the
ledger supplement, but do not replace, independently retained originals.
Independent custody qualification remains OPEN. Missing/failed evidence
attribution is descriptive and needs operator review.

## Design-only use under Linux/POSIX

From repository root, an operator may create a **non-authorized** register:

```bash
mkdir -p runs/t13-candidate
PYTHONPATH=src python -m babyai.eca01_registry plan \
  --study-id ECA01-pilot-candidate > runs/t13-candidate/plan.json
PYTHONPATH=src python -m babyai.eca01_registry init \
  --plan runs/t13-candidate/plan.json \
  --db runs/t13-candidate/register.sqlite \
  --receipt runs/t13-candidate/register.receipt.json
```

For status, use the same arguments with `status` instead of `init`.
The report will list 160 planned runs, 0 started, 0 completed, and 0
terminally accounted. It does not claim that 320,000 steps have been run.
Keep plan and receipt separately retained and do not overwrite existing
registers. Do not supply an approval reference until explicitly authorized.
The `start` / `finish` commands record lifecycle events only; they do not
launch the pilot. Use `--help` for their arguments. Root is bound at start
and must remain unchanged. A fully authorized plan must be generated
before the first start; do not edit an existing candidate plan.

## Technical verification

CPython 3.12.16; 49/49 local unittest tests PASS (15 ECA-00, 20 ECA-01,
14 new T13 tests). Tested all 160 planned identities without execution;
candidate roster exactness, seed pairing, missing authorization, legal
terminal dispositions and full accounting, explicit unresolved starts,
duplicate/unassigned rejection, partial and wrong configuration refusal,
receipt mismatch, read-only replay, root change and pre-existing artifact
refusal, plan and ledger tampering, lost acknowledgement, missing register
and unavailable artifact storage. Completion tests use a miniature
8-interaction technical fixture, not the comparative 2,000-step pilot.

Next gate: independently qualify data custody and reconciliation, freeze
operational resource budget, meaningful margins and scientific decision
rules, approve seed design and an actual study authorization. No automatic
promotion to pilot or scientific effectiveness claim.
