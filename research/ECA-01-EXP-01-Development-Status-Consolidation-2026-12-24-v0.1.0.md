# EXP-01 — Development status consolidation, 2026-12-24 (v0.1.0)

**DOCUMENTATION ONLY — EXP-G02 HOLD; EXP-G03 NOT AUTHORIZED; PRQ-10 HOLD-NOT-AUTHORIZED.**

This is a prospective, additive status ledger. It records the owner's reported Debian
development tests and the available handover; it does not qualify unsaved sources
or change the scientific ECA-01 design or release register. Repository snapshot:
`f9bca387af67f8a4e67bf509403e110446eac0d5` (merge PR #16). At that snapshot the only versioned reference-model
directory was `research/reference_models/prq07_f05`; the EXP-01 source packages
and earlier EXP reports were on the owner's notebook, not on GitHub.

## 1. Two separate research tracks

- ECA-01: technical baseline RQ01-F02 qualified and owner-approved only in its
  development scope (CPython 3.12.16 and 3.13.5, 129/129 reported regression).
  [Owner qualification](ECA-01-RQ01-F02-Prospective-Technical-Baseline-Requalification-v0.1.1.md).
  The 160-run Seed Freeze v2 remains binding; no pilot authorized.
- PRQ-07: B+C conceptual candidate; [F04 formal qualification](ECA-01-PRQ-07-F04-Formal-Protocol-and-State-Transition-Qualification-v0.1.1.md)
  and [F05 reference model](ECA-01-PRQ-07-F05-Executable-Protocol-Reference-Model-v0.1.0.md)
  are versioned. Reported 19/19 tests and bounded exploration of the symbolic model
  are not operational custody evidence. OC01–OC12 remain OPEN, no custodian.
- EXP-01: separate fixed synthetic developmental qualification; no pilot seeds,
  autonomous exploration, actual exploratory learning session or authorization.

## 2. EXP development evidence inventory

All PASS entries below are **reported component or fixed synthetic target evidence**
from the conversation of 2026-12-24, not a fresh execution on this GitHub tree.
Local ZIP/source versions and full raw evidence must be inventoried before any
claim that the source tree is reproducibly qualified.

| Stage | Reported development evidence | Disposition |
|---|---|---|
| G01 | 22/22 guard tests; direct launch exit 2 | Component PASS |
| G01-F01-R01 | 22/22 tests; 29/29 kernel/runtime checks; strict launch exit 0; negatives exit 2 | Component PASS |
| G01-F02 | Persistent synthetic experience journal and integrity qualification | Local package; retrieve full target evidence |
| G01-F03 | 32/32 each on CPython 3.13.5 and 3.12.16; direct launch exit 2 | Component PASS |
| G02-F01-R01 | 16/16 dependency tests; actual isolated learner probe PASS; original dependency parser refusal superseded within R01 scope | Component PASS |
| G02-F02 | 28/28; fixed bounded pipe probe PASS; direct launch exit 2 | Component PASS |
| G02-F03 | 29/29; two actual fixed synthetic commit-bound learner probes PASS; direct launch exit 2 | Component PASS |
| G02-F04-A/B | Reported synthetic end-to-end fault and checkpoint/replay qualification; full target logs to import | Local evidence, exact scope to reconcile |
| G02-F05 | Review assembled; readiness remains HOLD | Review only |
| G02-F05-R01 | 29/29; 8 attempts, 8 commits, 8 checkpoints, 17 exchanges, 34 observed process identities exited; strict verification exit 0; default exit 2 | Reported Debian PASS in static scripted scope |
| G02-F05-R02 | Earlier local intermediate run: 8 actual kernel calls, commits/checkpoints, 17 exchanges, outer PID namespace teardown; incomplete delivery, raw logs unavailable, later changes not regression-tested | HOLD; no deliverable, no target PASS |

The exact R01 reported hashes, R02 loss of workspace, local harness exceptions,
and implementable OpenCode handover are recorded in
[the R01/R02 handover](ECA-01-EXP-G02-F05-R01-Target-and-R02-Development-Handover-v0.1.0.md).

## 3. Outstanding actions (in order)

1. Preserve the notebook's local source and reports. Inventory exact EXP files
   and SHA-256 digests, match the delivered packages, and check source pins,
   report provenance, private paths, and absence of generated journals/logs,
   private material, seeds and unrelated drafts. Do not copy raw /tmp evidence
   to Git.
2. On a new branch from current main, stage only reviewed EXP-01 files through
   R01 (including earlier dependencies and target reports, not a speculative
   R02). Verify the diff is additive and qualified ECA-01 files unchanged.
   Record the exact source inventory and commit; review via separate PR.
   If a local file already exists at a path added by this consolidation,
   compare before switching or pulling; never overwrite untracked work.
3. Reimplement R02 prospectively in a separate directory and branch using
   the handover. Preserve actual-W0-only fixed vector, committed-prefix-only
   learner protocol, independently checked model, no automatic retry,
   hard release refusal. No adaptive dispatch or exploratory session.
4. Qualify final regression, strict Debian runtime/tool checks, actual
   isolation and teardown, whole-session bounds, durable retained evidence
   and target source hashes. A per-process resource limit or monitored
   logical byte budget is not a hard aggregate quota.
5. Revisit the F05 readiness obligations and precisely classify any residual
   risk. A new review and explicit owner decision would be required before
   any G03 session. No release mechanism is added by this document.

## 4. Effective status

[PRQ-10 historic register](ECA-01-PRQ-10-Readiness-Register-v0.1.0.json)
remains byte-identical to the inspected snapshot (disposition
HOLD-NOT-AUTHORIZED, pilot_authorized=false). Its 31 historical obligations
are not closed by EXP. PRQ-05 Seed Freeze v2 unchanged, PRQ-07 HOLD,
OC01–OC12 OPEN. EXP-G02 HOLD, EXP-G03 NOT AUTHORIZED, EXP-G04/G05 BLOCKED.

Only documentation is consolidated here. No code delivery for EXP is implied,
no new test execution, infrastructure change, network provisioning,
custodian appointment, pilot release or exploratory learning run.
