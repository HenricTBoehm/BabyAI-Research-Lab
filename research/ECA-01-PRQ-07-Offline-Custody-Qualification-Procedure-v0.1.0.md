# ECA-01 — PRQ-07 offline operational custody qualification v0.1.0

2026-12-24 · **PREPARED / HOLD — no custodian designated.**
Owner decision: prepare the offline qualification procedure only; do not
appoint a custodian, create accounts, provision a store, change permissions,
start a service or authorize the pilot.

Basis: [PRQ-F01](ECA-01-Custody-Hardening-PRQ-F01-v0.1.0.md),
[PRQ-F02](ECA-01-Seed-Namespace-Separation-PRQ-F02-v0.1.0.md).
This procedure is a candidate operational qualification, not evidence that
independent custody has already been achieved.

## 1. Non-substitutable roles and trust assumptions

| Role | Authority | Prohibited conflation |
|---|---|---|
| Owner | Approves actual design, role assignments, budget and release | Approval cannot substitute for evidence |
| Operator | Runs technical qualification / approved study, writes local artifacts, requests monotone anchors | No write, replacement, restore or privilege escalation over custodian store, service identity or trusted code |
| Custodian | Owns independent witness, immutable/latest-head continuity evidence, custody archives and restore | Does not alter operator outcomes or authorize scientific conclusions |
| Independent reviewer | Verifies handoff, role/access separation, reconciliation and closure | Neither operator self-attestation nor custodian self-approval is sufficient |

Choose independent identities, authority and retention arrangements before
provisioning. A separate path, process or UID alone is not independence if
operator can administer both, change privileges, restore witness or control
interpreter imports. A separate independently managed device is a possible
future design, but transport outside current local offline interface needs
its own approval and qualification.

No actual role holder, OS account, target host, storage or secret is selected
by this document. Never commit private real paths, identities, witness DBs,
keys or operational attestations to public GitHub.

## 2. Offline preflight (implemented, read-only)

`babyai.eca01_custody_preflight` prepares two separate reports for an
already-provisioned **sacrificial qualification store**. It does not create
or modify a store, start a service, assign a role, or execute a learner.
Use distinct actual non-root effective UIDs. The custodian verifies
owner-only store and parent, file type and link count, ownership of the
socket, protected (non-group/world-writable) ancestor paths, source
inventory and identity of the initialized store. Its JSON envelope
contains canonical attestation SHA-256.

On the designated Linux target, after separate provisioning authorization,
custodian runs (placeholders, not actual configured paths):

```bash
PYTHONPATH=PROTECTED_INSTALL/src python -m babyai.eca01_custody_preflight \
  custodian --store SACRIFICIAL_STORE --socket APPROVED_SOCKET \
  --operator-uid OPERATOR_UID > custodian-attestation.json
```

Provide the exact attestation and digest by an independently authenticated
offline handoff to operator/reviewer. A hash provided in the same file is
not authentication. Operator runs under their own principal:

```bash
PYTHONPATH=OPERATOR_INSTALL/src python -m babyai.eca01_custody_preflight \
  operator --attestation custodian-attestation.json \
  --pinned-sha256 INDEPENDENTLY_VERIFIED_DIGEST \
  --qualification-stream qualification:preflight > operator-report.json
```

Only after both roles pass the identity precheck, the operator attempts
read-only open and write-open **without** create/truncate/write of the
sacrificial actual witness file. Require permission denial, not missing
file. Check ancestor replacement permissions and custodian code
non-writability; check pinned store identity and actual peer UID via
AF_UNIX SO_PEERCRED on a read-only head request. The reports deliberately
refuse same-UID/root, missing or tampered attestation, missing socket,
unexpected store/UID, insufficient access restrictions. The procedure
chooses AF_UNIX as the initial conservative offline target; an authenticated
broker alternative needs separate review. The previous same-UID stdio
fixture cannot qualify independence.

Preflight also inventories Python sources under the custodian package.
Reviewer must additionally inspect interpreter/venv/site-packages,
trusted entrypoint, PATH/import/environment and service configuration,
ACLs, groups, escalation/administration and snapshot/backup privileges.
The conservative permission preflight is not a comprehensive sandbox,
privilege audit, cryptographic signature or proof against a malicious
administrator. The attestation is operator/custodian supplied; reviewer
must check real conditions. No actual account-level positive preflight
was executed here. Local same-UID/missing-socket and negative logic
tests passed. A preflight pass means only PRECHECK-PASS; PRQ-07 HOLD.

## 3. Qualification evidence matrix (all operational rows OPEN)

Use a fresh dedicated sacrificial store and new v2 **development** seeds.
No pilot assignments or real historical evidence may be modified. Capture
before/after exact counts/heads, expected/observed result, UTC or offset
timestamp, actual responsible role, software/source identities, storage
configuration, artifact hashes and approved disposal/retention. Fault
injections must affect sacrificial copies only; never simulate power loss
or change permissions on a live study.

| ID | Check and required evidence | Status |
|---|---|---|
| OC01 | Owner-designated distinct roles; access/privilege and threat model review | OPEN |
| OC02 | Custodian attestation + pinned independent handoff + operator preflight on target | OPEN |
| OC03 | Demonstrate operator cannot read/write/replace/restore witness, code, identity, privileged service or independent archive; prove no escalation rights | OPEN |
| OC04 | Fresh plan/genesis, exact per-event witness ACK before learning; both run and register chain audits | OPEN |
| OC05 | Reject stale or foreign witness, one/both local artifact rollbacks, whole-run reuse and duplicate enrollment against anchored latest head | OPEN |
| OC06 | Interruption before local commit, after DB commit before local receipt, before witness commit, after witness commit before ACK; preserve pending/uncertainty | OPEN |
| OC07 | Witness unavailable or unavailable external archive/acknowledgement: stop; no silent resume | OPEN |
| OC08 | Custodian restart and independently retained latest head/identity continuity; detect witness rollback using independent backup/anchor authority | OPEN |
| OC09 | Independent export of originals including SQLite sidecars/consistent backups, receipt, pending marker, plan, source IDs, external anchors and custody record; restore/read-only replay on quarantine copies | OPEN |
| OC10 | Controlled sacrificial interrupted writes/power-loss test appropriate to target storage, with fail-closed and recovery evidence | OPEN |
| OC11 | Reviewer-approved reconciliation (see below) and evidence retention/disposal/access control | OPEN |
| OC12 | Full-horizon development-only target-host operational overhead, capacity and archive transfer benchmark, owner-approved limits (PRQ-08 interface) | OPEN |

Previous PRQ-F01 source-level and simulated-process tests are useful
engineering evidence but do not complete these operational checks.

## 4. Witness continuity and archive/restore

Before any run, independently anchor plan/roster/source/manifest digests.
Retain exact monotone witness head and count for every register transition
and per-run event. Define independent archive and incremental head
confirmation cadence; document unprotected interval between independently
retained confirmations. A synchronized copy controlled by the same
operator is not an independent witness. If the sole trusted witness AND
local DB/receipt are rolled back together, the prototype cannot detect it:
require a separately retained latest-known-head authority and checks
before resume/recovery/terminal decision. Never claim that these controls
protect against arbitrary collusion or all administrator compromise.

Custodian retains witness and separately archived originals; an anchor is
not a backup of data. Preserve SQLite backups/sidecars consistent with
storage semantics and use immutable/access-controlled evidence copies.
Use independently managed version/retention policy (not automatic
overwrite). Test restore to quarantine, never restore over original work.
Compare against latest independently recorded head and custody metadata.
A stale witness replica must not become the new current authority.

## 5. Reconciliation and closure

On mismatch, pending transaction, missing authority/receipt, or uncertainty:
stop; preserve artifacts without editing/deleting/regenerating; capture
the existing `eca01_hardened diagnose` triage (head equality alone is not
replay qualification). Custodian audits its own retained chain. Reviewer
identifies latest independently known commit/uncertainty, verifies original
evidence and replays quarantine copies. Record disposition under the
original assignment; no silent replacement or retry. Require separately
approved recovery procedure if restoring a blocked register is necessary.
No automatic repair, deletion of pending marker or fabricated receipt.

For each OC row the evidence record must contain qualification ID, role
identity, software/source digests, pinned store/stream identity (private),
expected vs observed result, artifacts and checksums, timestamps, status
PASS/FAIL/HOLD, unresolved limitations, reviewer decision and evidence
location. All mandatory rows must pass independently; do not average
gates. Owner signs off only after reviewer approval and actual target-host
qualification; PRQ-08/09/10 remain separately applicable.
No choice of custodian or new infrastructure in this turn. **PRQ-07 HOLD.**
