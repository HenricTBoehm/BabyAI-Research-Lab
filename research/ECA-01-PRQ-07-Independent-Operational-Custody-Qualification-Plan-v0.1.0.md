# ECA-01 — PRQ-07 — Independent Operational Custody Qualification Plan v0.1.0

2026-12-24 · **PREPARED / HOLD — prospective design only.**

## 1. Authority, scope and reference baseline

This supplementary plan operationalizes the existing [offline custody qualification procedure](ECA-01-PRQ-07-Offline-Custody-Qualification-Procedure-v0.1.0.md) without replacing it, the historical [PRQ-10 register](ECA-01-PRQ-10-Readiness-Register-v0.1.0.json), or the [PRQ-08 resource contract](ECA-01-PRQ-08-Resource-Qualification-v0.1.0.md). The [RQ01-F02 report v0.1.1](ECA-01-RQ01-F02-Prospective-Technical-Baseline-Requalification-v0.1.1.md) records the technical Owner decision dated 2026-12-24.

| Reference | Identity |
|---|---|
| Qualified technical candidate | `32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485` |
| Technical integration (PR #12) | `97547a09ee88794bb36c8191cddf3f94238ae2be` |
| Qualified source tree | `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7` |
| Documentary integration (PR #13) | `282bb0a39a481ea8ea66a096f162a3fbe87ff457` |
| Historical REL01 reference | `387b534cdf12efa615c0c6b4f061178d431694ba` |

The documentary integration adds the qualification report and does not change the qualified executable source. Actual target interpreter, environment, source inventory, plan and stores must still be bound prospectively. Historical attestations, receipts and anchors cannot be re-bound by editing their digests.

**Current authorization:** document preparation only. No person, account, credential, service, store, host or archive medium is selected or provisioned. No custody preflight, fault injection, resource probe, learner interaction or pilot is authorized by this plan. No gate status changes. All OC01–OC12 remain OPEN and PRQ-07/PRQ-10 remain HOLD; PRQ-05 Seed Freeze v2 is unchanged.

## 2. Role and independence matrix

The entries describe roles to be filled later. They are not appointments. The Owner retains decision authority but approval cannot substitute for applicable evidence or independent review.

| Role | Required capability | Permitted access and actions after separate authorization | Independence and exclusions |
|---|---|---|---|
| Owner | Research governance, understanding of scope, stop rules and evidence review | Approve design, appointments, target configuration, retention, test boundaries and later decision; inspect reviewed evidence | May not count self-approval as independent review; must disclose administration and other roles |
| Experiment Operator | Run bounded offline Python development qualification, collect exact evidence and stop on inconsistency | Read approved code, write own scratch/register/run artifacts, request protocol-permitted witness operations and receive ACKs; read independently approved head/transfer evidence | No control over custodian account, protected interpreter/service configuration, witness storage, snapshots, restore, latest-head authority or independent archive; no sudo/admin-equivalent path to them |
| Custodian | Linux privilege/storage management, witness operation, durable export/restore and incident handling | Administer only the entrusted protected custody environment, authenticate handoffs, retain exact heads/identity, audit own chain, export originals to independent storage | Independent of operator's effective control; cannot edit operator results, create replacement runs, set scientific decisions or self-approve custody |
| Independent operational reviewer | Linux access-control and threat-model competence, reproducibility, SQLite integrity and audit | Read authorized private evidence and independently verify permissions, handoff, replay, head continuity, failure dispositions and limits; approve/reject specific evidence | Neither operator nor custodian nor the person whose operational work is being judged; disclose any shared administrative control or conflict |
| Independently retained latest-head / archive authority | Independent retention, rollback detection, authenticated confirmation, bounded restore | Preserve authenticated head/count/identity confirmations and immutable or independently versioned archives; provide authenticated retrieval and confirmation to reviewer | Must be outside the rollback/replacement authority of the protected witness as well as operator for the stated joint-rollback threat; a copied directory or second process under the same rollback authority is insufficient |
| Independent scientific reviewer | Scientific design, blinded/prospective analysis and decision rules | Only the information required under separate PRQ-09 protocol approval | No scientific conclusion from custody checks; no changes to frozen seeds, order, comparison or endpoints |

One person may not satisfy two roles whose controls depend on their independence. Any proposed combination of other roles requires explicit documented conflict/privilege assessment and independent review before qualification; do not assume independence from job titles. Define who can grant/revoke privileges, recover accounts, restore disk snapshots, alter trust roots and authorize evidence disposal. A person acting as operator while retaining administrative control over protected custody cannot be counted as independent of that custody merely by using a non-root session.

Information is minimized per purpose. Operator receives approved plan references, protocol responses and authenticated public digests, not custodian credentials or direct file access. Custodian receives the information necessary for anchor/transfer duties but no authority to alter learner outcomes. Reviewer is granted read-only evidence access through an authorized handoff, including private identity and privilege proofs; no public publication of identities, keys, actual credentials, private paths, raw stores or evidence. No learner receives hidden simulator state, test truth or future assignments beyond the existing protocol.

## 3. Prospective deployment alternatives (no selection)

| Candidate | Conditions for admissibility | Principal limitation |
|---|---|---|
| A — one Linux target, AF_UNIX with distinct non-root roles | Independent administrative stewardship; operator cannot use sudo, privileged groups, service management, equivalent escalation, writable imports, replacement, snapshots, backup or restore to control custody. Confirm actual peer UID and authenticated identity. Independent latest-head/archive retention outside the shared rollback authority is still required. | Merely creating another account on a notebook administered by the operator fails the independence requirement. Shared host failure and administrator trust are explicit residual risks. |
| B — separately managed custody host/device | Distinct administration and independent rollback/retention authority, approved authenticated transport, protected trusted runtime, explicit joint-resource boundary, evidence of outage/ACK refusal and review. | Existing local AF_UNIX peer credentials do not authenticate a remote host. Requires separately approved transport design, implementation and qualification before use; no transport assumed or provisioned. |
| C — offline external evidence retention supporting A or B | Separate authenticated latest-head confirmation and independently managed archive media/version retention, with no operator replacement rights, explicit cadence and safe quarantine restore. | An offline copy alone cannot provide synchronous witness ACKs. It complements, not replaces, independent live custody, and must be checked before resume or terminal decision. |

For a future single-host candidate the operator's administrative rights must actually be absent, not merely unused, and the independent reviewer must verify the whole escalation and replacement path. Evaluate whether this is realistic before choosing it. For a separate host, no remote access or network feature is authorized; the currently qualified transport is local only. There is no selection of A, B or C in this plan.

Threat model: accidental failure, process interruption, stale/reused or foreign witnesses, operator-side modification/rollback, whole-artifact replacement, missing ACK, missing evidence, and joint rollback of local artifacts and the sole witness. Trusted role and administration boundaries are explicit. Do not claim protection against arbitrary collusion, all administrator compromise, physical destruction or an unverified/latest-head authority. A hash gives integrity relative to trusted reference bytes, not identity or authentication. Separate filesystems, accounts, VMs, cryptographic digests and synchronized replicas under a common administrator do not alone establish independence.

## 4. Protected custody and independent retention design requirements

Proposed evidence flow after authorization, not implemented infrastructure:

1. Operator creates fresh **DEVELOPMENT ONLY** plan/identity under approved bounds. Custodian and reviewer authenticate exact source, plan, roster, manifest and initial witness/store identities before enrollment. Use new development identifiers and seeds only, never the pilot namespace.
2. On run and register transitions the operator uses the existing monotone witness protocol; a confirmed ACK is required at the protocol boundary before continuing learner activity. Preserve DB, receipt, pending marker and confirmed head/count as produced. No reconstruction of missing data and no manual advancement.
3. Custodian retains the live chain and the independently managed latest-head authority retains authenticated identity/count/head confirmations with explicit cadence. Specify the maximum unconfirmed interval and the response to missing, late, contradictory or stale confirmations. Before enrollment, recovery/resume and terminal disposition, reconcile against independently authenticated latest head. On uncertainty stop; do not substitute a stale replica.
4. Custodian transfers originals to a separately controlled archive with authenticated manifest, receipt/ACK, custody history, size/digest checks and version retention. The evidence manifest covers DB, receipt, pending state, SQLite sidecars or consistent backup, register, plan, source/runtime inventories, witness chain and external confirmation, logs and phase/failure records. An anchor is not a data backup; an ACK is not evidence that omitted artifacts were archived.
5. Reviewer verifies latest head and archive manifest against originals, restores only to a quarantine copy with no writeback rights, checks read-only/replay output and records any discrepancy. The authority over original retention is separate from ability to restore a test copy.

Document for approval: actual protected interpreter/venv/site-packages, executable and import path, environment, service identity/configuration, owner-only store, ancestor directories, groups/ACLs, privilege escalation and administrative rights, archive/snapshot/backup/restore control, physical access and account recovery. The existing read-only preflight is required where applicable but is not a comprehensive privilege audit or a signature. A matching UID from SO_PEERCRED authenticates the local peer credentials for that session, not absence of administrator control.

## 5. Acceptance protocol and evidence register

The following is a prospective expansion of the twelve requirements in the historical PRQ-10 register, not a new gate register. All statuses OPEN. No evidence or review references exist for these operational checks. All actual probes require separate approval of roles, target, limits, retention, and sacrificial scope. The historical dependency graph controls sequence.

| ID | Depends on | Acceptance criterion and minimum evidence | Status |
|---|---|---|---|
| OC01 | — | Owner records distinct designated roles and selected topology, explicit threat/trust model and privileges, conflicts and recovery authority; independent reviewer confirms non-conflation. | OPEN |
| OC02 | OC01 | Custodian attestation on pre-authorized sacrificial store, digest independently authenticated and pinned by operator, two reports with matching store/source and actual peer identity; positive preflight and reject missing/tampered/wrong identity. | OPEN |
| OC03 | OC02 | Reviewer verifies actual ACLs, groups, escalation, protected runtime and service, ancestors, account administration, snapshot/backup/restore and archive control. Operator cannot read/write/replace/restore protected store or change trusted identity/code; safe open-only permission-denial tests on sacrificial file (not missing-file errors). | OPEN |
| OC04 | OC03 | Fresh authorized development plan/genesis, exact per-event witness ACK before continuing, independently audited run and register chain; captured count/head/receipt correspondence and baseline bindings. | OPEN |
| OC05 | OC04 | Separate sacrificial challenges: stale/foreign witness, one and both local artifacts rolled back, whole-run reuse and duplicate enrollment. Refusal before unauthorized continuation, original evidence preserved. Compare independently known latest head; no silent replacement. | OPEN |
| OC06 | OC04 | Four interruption windows: before local commit, after DB commit before receipt, before witness commit, after witness commit before ACK. Record exact pre/post counts, heads, receipt and pending state; conservative refusal where uncertain rather than re-generating evidence. | OPEN |
| OC07 | OC04 | Witness, archive or confirmation/ACK unavailable or invalid; authorized bounded tests stop under missing evidence without silent resume, preserve original files and uncertainty, record attempted work. | OPEN |
| OC08 | OC04 | Controlled custodian restart, audit chain and independently retained latest identity/head continuity; sacrificial stale witness restore rejected even if local artifacts agree. No authority promotion from stale replica. | OPEN |
| OC09 | OC04, OC08 | Independent complete export (including sidecars/consistent backups and pending state), authenticated manifest/ACK, quarantine restore and read-only exact replay; archive proof bound to original identities and independently known head. | OPEN |
| OC10 | OC04 | Independently approved isolated interrupted-write/power-loss challenges appropriate to declared storage, with fail-closed and recovery evidence; never power-cycle or corrupt a live or non-sacrificial store. If safe target-appropriate method unavailable, remains OPEN. | OPEN |
| OC11 | OC05–OC10 | Reviewer verifies reconciliation for every failure or ambiguity, retention/access/disposal approval, custody history, disposition and evidence preservation. No deletion of pending marker, fabricated receipt or replacement assignment. | OPEN |
| OC12 | RQ07 | Independent corroboration of full-horizon development-only measurements, complete archive transfer/restore, qualified resource boundaries and Owner-approved limits, with no omitted failed work. PRQ-08 criteria and evidence must be met. | OPEN |

For every future check record qualification ID; exact code commit/tree and source hashes; runtime/toolchain, host/storage and transport identity; private principal and reviewer identities with role references; pinned store/stream and approved development scope; expected versus observed outcome; before/after counts/heads and pending/receipt state when applicable; command/method, timestamps with offset, exit code and limits; evidence manifest/digests, authenticated custody/transfer history; limitations and disposition; evidence/review reference; and explicit reviewer outcome. Use OPEN for no evidence, HOLD/BLOCKED for unresolved prerequisites or uncertainty, FAIL for unmet executed criterion, PASS only after applicable evidence and review. No averaging, self-attestation or retrospective criteria relaxation. Do not insert this candidate table into the historical register as closure evidence.

## 6. Sequence and PRQ-08 interface

- Preparation now: scope/role matrix, topology comparison, evidence template and acceptance criteria only.
- Future separate decision A: choose and authorize actual roles and topology, target boundaries, private authentication and retention, provisioning and independent audit. No provisioning until approval. Perform OC01→OC02→OC03 in that order; any uncertainty stops subsequent work.
- Future separate decision B: authorize sacrificial development qualification only with limits and isolated fresh stores. Perform OC04, then OC05/06/07/08/10; OC09 requires OC04 and OC08; OC11 follows OC05–OC10. Preserve all attempted evidence.
- RQ01 target capacity/identity is independent of OC closure and remains open despite technical runtime qualification. RQ02 depends on RQ01 plus OC01–OC11, **not OC12**. After qualifying the applicable REL02 prerequisites, RQ03 calls for two separately authorized full-horizon development probes (16 runs/32,000 steps total). RQ04/05/06, SQ03 and REL02 are inputs to RQ07 as specified in the historical register. Only after RQ07 can OC12 be independently corroborated. Do not require all PRQ-07 closure before the RQ02 mini; that would create a circular prerequisite. No numerical caps or new scientific contract proposed here.
- Final separate decision C: OC01–OC12 must all pass, independently reviewed and approved by Owner, with current evidence bound to exact operational candidate. The technical Owner decision in RQ01-F02 does not grant A, B or C. Any future change to topology, privilege, trust roots, runtime, source, archived authority or storage may require requalification before reliance; reviewer and Owner determine scope prospectively.

## 7. Decision package to prepare before actual qualification

Obtain explicit answers later; none are supplied here:

- Who may actually administer and recover the operator account, witness service and archive? Is operator excluded from these authorities?
- Who is willing and competent to act as custodian and independent operational reviewer? What conflicts exist?
- Which topology, protected transport and independently retained latest-head/restore authority are feasible?
- What authenticated offline handoff will be used? Who holds trust roots, and who can revoke or replace them?
- What maximum confirmation gap, stop condition, evidence retention/access/disposal and approved storage/fault boundaries are acceptable?
- What target/resource constraints and development-test limits can be safely authorized for actual qualification, independently of any pilot?

The decision package must include the actual role acceptance and conflict disclosures, approved topology/privilege map, threat-model review, precise protected runtime/source binding procedure, authenticated handoff/retention and restore policy, safety limits, test order, evidence templates and review authority. Leave identities, target and thresholds unset until a separate Owner decision. No contact or appointment in preparation.

## 8. Present disposition

**PREPARED — candidate plan awaiting documentary review.** Technical development evidence is not operative evidence. All twelve OC obligations OPEN, all 31 PRQ-10 obligations remain unchanged, no seed changes, no actual qualification runs, no provisioning, no operational authority inferred. PRQ-07 HOLD; PRQ-08/09 and operational REL01 remain unresolved. **PRQ-10 HOLD-NOT-AUTHORIZED; no pilot release.**
