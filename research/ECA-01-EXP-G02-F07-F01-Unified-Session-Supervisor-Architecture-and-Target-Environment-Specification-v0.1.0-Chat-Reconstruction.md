# EXP-G02-F07-F01 — Unified Session Supervisor Architecture and Target Environment Specification

**Original conceptual version:** 0.1.0  
**Document status:** Chat-derived reconstruction, 24 December 2026  
**Disposition:** CONCEPTUAL DESIGN — STATIC CONSISTENCY REVIEW; NOT AN OPERATIONAL QUALIFICATION

## Provenance and scope

The F07-F01 architecture was delivered as a conceptual response in the BabyAI research conversation dated 24 December 2026, not as a separate original file or Git commit. This document conservatively reconstructs its substantive requirements, equations and status for SBC-02. It is not a byte-identical copy of a previously existing file and has no historical file digest. The new digest identifies only this reconstruction. The original conversation contained a diagram; its relationships are captured in text here. No new infrastructure selection or operational authority is granted. The unpublished local F07 report and R02 implementation cannot be independently checked from this reconstruction.

SBC-01 canonical reference: commit `f8d73886990f3ce3647ce07046fd5f5897f92c71`, tree `906b7d1364c4eed9a5bce6b21845c286f358d134`. These identifiers are the existing source reference, not a claim that F07-F01 is included in that commit.

## 1. Architecture and responsibilities

Within a trusted target environment, a Unified Session Supervisor is independent of the learner and provides deadline enforcement, process enforcement, memory enforcement, storage enforcement, evidence verification and failure containment. It grants only bounded session authority to the controller. The controller handles the protected environment and persistent journal and communicates with the isolated learner through the bounded protocol. The learner has no resource or release authority.

- Owner: approves scope and budget.
- Supervisor: enforces approved limits and controls session completion.
- Controller: validates actions, manages experience and mediates model updates.
- Environment: provides permitted observations and transitions.
- Learner: develops learning state from confirmed experience.
- Persistence layer: retains journal, receipts and integrity evidence.

The learner must not change its supervisor, limits, authorization or evidence. The architecture assumes trusted host administration; it does not establish protection against a privileged administrator or independent PRQ-07 custody.

## 2. State model

INITIALIZING — verify authorization, integrity and resource enforcement prerequisites.
RUNNING — only authorized session operations.
STOPPING — no new interactions or learning operations.
CLEANUP — controlled termination and evidence preservation.
COMPLETED — successful controlled completion only when every required closure condition is verified.
HOLD — fault, uncertainty or missing required evidence; terminal for this session.

Normal path: INITIALIZING -> RUNNING -> STOPPING -> CLEANUP -> COMPLETED.
Errors after work processes start require best-effort stopping and cleanup before disposition HOLD. An initialization failure with no started work processes may go directly to HOLD. COMPLETED and HOLD are terminal for the session; resumption requires a separately authorized new session.

## 3. Safety invariants

- RUNNING implies A AND I AND E, with A valid authorization, I verified integrity and E qualified enforcement mechanisms.
- ModelUpdate(e_n) implies VerifiedDurableCommit(e_n) AND RUNNING.
- COMPLETED implies CleanupVerified AND EvidenceVerified AND NoViolation.

Pending, uncertain persistence or an unknown process state precludes successful completion. A learner may not adjudicate its own fulfillment of these conditions.

## 4. Approved F03-D resource envelope (not a general operational authorization)

| Resource | Bound | Debian candidate |
|---|---:|---|
| Concurrent test and monitoring processes, including descendants | 4 | delegated cgroup v2 process limit |
| Virtual address space per process | 128 MiB | RLIMIT_AS |
| Summed virtual address-space budget | 512 MiB | joint process and address-space bound |
| Additional aggregate evidence, including logs and temporary artifacts | 128 MiB | hard filesystem or bounded-volume quota |
| Total runtime | 300 s | external monotonic watchdog |
| Work phase | 240 s | fixed absolute deadline |
| Cleanup reserve | 60 s | bounded cleanup |
| Per test | 20 s | per-test deadline |
| Automatic retry | 0 | terminal session logic |

Supervisor resources are included in the budget. The process bound includes descendants. Individual file limits are not aggregate storage limits. The design reserves a share of the evidence budget for failure and terminal evidence, with sizing still open. None of the candidate enforcement mechanisms are deemed qualified by this conceptual document.

## 5. Deadline model

Let t0 be monotonic time immediately before the first authorized session operation. D_work = t0 + 240 s; D_total = t0 + 300 s. Initialization, integrity checks, journal operations, process management, communication, model verification and normal completion belong to the work phase. No new learning or test work may begin after work expiry; the cleanup reserve does not authorize retries. A timeout or unknown termination must go to HOLD with best-effort evidence preserved.

No guarantee of timely termination under arbitrary kernel failure or uninterruptible I/O is asserted. Unconfirmed cleanup is an unresolved incident, not successful completion.

## 6. Failure handling

| Event | Required conceptual response |
|---|---|
| Failed preflight | No start |
| Deadline exceeded | Stop work and begin cleanup |
| Process crash | Identify and terminate descendants in a controlled manner |
| Blocked communications | Close/terminate communication; no retry |
| Uncertain persistence | No model update; preserve evidence |
| Storage limit reached | Deny further work |
| Tampered evidence | HOLD |
| Incomplete cleanup | HOLD; record remaining resources |

Main-process exit is not proof of descendant termination.

## 7. Target environment specification

TE01 qualified Debian/kernel; TE02 proven cgroup-v2 delegation; TE03 enforceable process limit; TE04 qualified Python runtimes; TE05 address-space enforcement; TE06 nonvolatile filesystem with hard evidence quota; TE07 private canonical journal path; TE08 network isolation; TE09 learner-independent watchdog; TE10 process identity and cleanup evidence; TE11 source/candidate/configuration integrity; TE12 adequate supervisor and fault-handling reserve.

Potential target environments are the existing notebook, a dedicated virtual machine, and a separate physical host. These are candidates, not a selected option. The notebook requires further qualification; VM and physical target also require qualification and neither automatically establishes independent custody.

## 8. Conceptual consistency review and remaining evidence

The separation of learner, controller and supervisor, terminal state logic, admission prerequisites, commit-bound learning and supervisor-inclusive budget are conceptually consistent. Actual enforcement, fault-path cleanup, target environment qualification and independent custody are unverified/open. Static conceptual consistency is not formal model checking or operational proof. The F07-F02 executable reference model supplies symbolic development evidence only; it is not an enforcement adapter.

Development structure originally proposed: F07-F01 architecture; F07-F02 executable reference model; F07-F03 platform enforcement adapters; F07-F04 synthetic integration; F07-F05 target qualification. R02-F04 and R02-F05 should contribute requirements to the shared supervisor instead of duplicate/conflicting controls. This document makes no additional implementation authorization.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**

No infrastructure decision, implementation, exploration, or pilot authorization follows from this reconstructed document. Before inclusion in SBC-02, the owner must accept its provenance as a reconstructed conceptual source, not a recovered original artifact.
