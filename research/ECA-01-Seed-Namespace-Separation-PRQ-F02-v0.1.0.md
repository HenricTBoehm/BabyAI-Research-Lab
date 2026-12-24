# ECA-01 — Seed Namespace Separation (PRQ-F02) v0.1.0

2026-12-24 · **Technical remediation PASS for the registered domain and
documented inventory. PRQ-05 final roster approval HOLD. Pilot HOLD.**

Baseline main `8d12fb1d2f636f3f42dedeaea2bb74861f705d0d` (PR #5 and #6 merged).
Context: [Pilot Readiness Qualification](ECA-01-Pilot-Readiness-Qualification-v0.1.0.md),
[Custody Hardening](ECA-01-Custody-Hardening-PRQ-F01-v0.1.0.md),
[T13 historic roster](ECA-01-T13-Assignment-Roster.csv).

## 1. Finding and remediation

The historic candidate and its miniature T13 technical plan share 4 seed
values. Preserve the old plan and code as historical evidence, not as the
prospective pilot design. Entire 80-value historic candidate is reserved,
including values never executed. No pilot outcomes were observed to make
this change.

The new derivation uses a versioned canonical JSON array:
`["eca01-seeds-v2", domain, stream, fixture, replicate]`.
Take the first 64 bits of SHA-256, mask to the low 62 bits, and OR the
domain tag shifted left 62 bits:

```text
seed = (tag << 62) | (first64(SHA256(canonical_key)) & ((1<<62)-1))
development-v2: tag=1 (top bits 01)
pilot-v2:       tag=2 (top bits 10)
```

These disjoint unsigned 64-bit numerical ranges guarantee cross-domain
separation by construction, not merely by probable hash noncollision.
This does not prove injectivity within a domain or against historic seeds;
explicit exhaustive finite-set checks address both. Valid keys: environment
or policy stream; E0 or E1; integer replicate 0..19 (no bool or out-of-range
replicate). A domain's 80 keys must map to 80 distinct seeds. Any collision
or invalid key halts; no automatic reseeding. Shared seeds across policies
in the same fixture/replicate/stream are intentional pairing; no claim
that realized trajectories are identical.

## 2. Bound inventory and prospective matrices

- [Historic seed inventory](ECA-01-PRQ-F02-Historical-Seed-Inventory.json):
  103 distinct reserved values (not 103 executed runs). Sources: full
  previous candidate, T13 miniature, custody miniature (including CLI
  smoke), ECA-00 and ECA-01 regression literals, documented seed 123/456
  CLI, PRQ technical seeds 900000001..900000006. The two retained local
  ECA-00 demo databases were privately inspected read-only: both seed 42;
  no additional value. Inventory is repository/documented evidence, not
  verified exhaustive of unknown external experiments.
- [Pilot v2 candidate roster](ECA-01-PRQ-F02-Pilot-Roster-v2-CANDIDATE.csv):
  20 replicates, 2 fixtures, 4 policies, 160 unique assignments, 2,000
  interactions per assignment, 320,000 total **planned**, zero executed.
- [Development v2 technical roster](ECA-01-PRQ-F02-Development-Roster-v2.csv):
  replicate 0, 2 fixtures x 4 policies, 8 assignments at 8 interactions.
  All 80 potential development domain seeds (replicates 0..19) are checked,
  even though only 4 distinct seeds occur in this miniature roster.

| Set comparison | Observed |
|---|---:|
| Historic candidate / historic T13 technical | 4 |
| Pilot v2 / development v2 (full registered domains) | 0 |
| Pilot v2 / historic inventory | 0 |
| Development v2 / historic inventory | 0 |
| Pilot v2 distinct seeds | 80/80 |
| Development v2 distinct seeds | 80/80 |

Raw CSV SHA-256:
pilot `5d0b902a0dcfe4438dba103f3fc8b3ed8cedb3f91900eaa1266da257974b3af0`;
development `50f7c9f5388213f2fddd99e6bcd21bbdc40851b33babac2cde35351c9bcc56a1`.
Historical inventory canonical JSON digest:
`fb434a668ec9341f1f4e76ce5bbbdb778b0da29878c30c937dd6431bdf63b4bf`.
Distinguish raw file digest from canonical object digest.

Owner must disclose additional known numeric seeds before approval. Use
`verify --known-seed N` (repeatable), including negative aliases (Python's
integer seeding uses absolute value). A collision fails closed. For any
noncolliding additional values use the same flags on `plan`; the sorted
additional list and full exclusion digest are bound in plan/run manifests.
No silent reseeding, no edit of old matrix. The resulting plan needs its
own prospective review; no final roster approval is asserted here.

## 3. Integration with Custody v1

The new opt-in module uses the same hardened monotone journal, lifecycle,
learner and evaluator. It binds namespace, exact derived seeds, canonical
roster digest, derivation and source identity, historic inventory digest
and additional exclusions in the register and each run manifest. It
rejects mixed seeds, altered manifest, old/unbound design, source changes
and pinned custodian mismatch before register open. Historic module code
and manifests, v1 CSV and preceding qualification records are unchanged.
Do not reuse v1 plan IDs or local files; new prospective study ID
ECA01-pilot-v2-candidate. The new pilot interface refuses start regardless
of approval reference; actual authorization requires a separately reviewed
change. Legacy standalone development interfaces are not pilot paths.

Design-only commands, no custodian needed:

```bash
PYTHONPATH=src python -m babyai.eca01_seed_namespace verify
PYTHONPATH=src python -m babyai.eca01_seed_namespace roster
PYTHONPATH=src python -m babyai.eca01_seed_namespace roster --technical
```

For custodied technical use the same connection arguments as the published
hardened CLI (`--socket` or `--broker`, `--store-id`, `--custodian-uid`)
and `plan --study-id ECA01-development-v2 --technical`. Use the new
module for init/status/start/run/finish, fresh operator paths and fresh
stream IDs, target 8. No actual custodian selected; tests use temporary
same-UID stdio process simulation. Do not initialize a prospective pilot
on behalf of an unappointed custodian.

## 4. Verification

CPython 3.12.16; `PYTHONPATH=src python -m unittest discover -s tests -v`.
91 tests discovered, 90 passed, 1 AF_UNIX-specific skip (sandbox EPERM).
76 existing tests unchanged (75 passed + skip), 15 new passed (11 F02,
4 PRQ-07 preflight). Verified finite key injectivity, direct formula,
historic/cross-domain disjointness and collision refusal, block balance,
pairing, full 160 assignment metadata, byte-exact checked-in roster,
manifest/namespace validation, candidate start refusal, one 8-step
custodied v2 technical completion with split exact replay, read-only
completion and register reopen. No outcomes used to tune or approve
the seed design. Historical v1 tests still reproduce their legacy seed
assignments; all those seeds remain reserved.

**PRQ-F02 technical remediated. PRQ-05 remains HOLD until owner confirms
additional historical seeds and approves final frozen roster.** PRQ-07
independent operational custody, resources, analysis decisions and
actual pilot release remain independent gates. No pilot study executed.
