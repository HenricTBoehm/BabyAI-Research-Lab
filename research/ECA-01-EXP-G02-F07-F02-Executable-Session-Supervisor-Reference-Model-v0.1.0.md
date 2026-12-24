# EXP-G02-F07-F02 — Executable Session Supervisor Reference Model v0.1.0

**Disposition: PASS — synthetic reference-model qualification only.**
**Operational enforcement: UNVERIFIED.** EXP-G02 HOLD; EXP-G03 NOT AUTHORIZED; PRQ-10 HOLD-NOT-AUTHORIZED.

## Scope and binding
This additive, isolated development candidate implements the conceptual F07-F01 architecture as discussed in the research conversation. The canonical existing EXP-01 source baseline is commit `f8d73886990f3ce3647ce07046fd5f5897f92c71`, tree `906b7d1364c4eed9a5bce6b21845c286f358d134`. This package is not an edit of that baseline. The unpublished local R02/F07 reports and worktree were not available to the implementation environment. Their exact source bindings and compatibility must be verified locally before adoption. No Git publication, infrastructure selection, operational start, learner, exploration, or pilot occurred.

The model is deliberately pure Python, with frozen value types and a transition function. It neither probes nor controls the operating system. All authority, integrity, resources, durability and cleanup inputs are symbolic synthetic propositions, not authenticated real-world evidence. The direct script and launch API always refuse a launch. Do not use this model as an operational guard.

## State protocol
INITIALIZING admits only a matching synthetic session with all eight required evidence propositions. Failure before admission is terminal HOLD. RUNNING accepts a fixed test plan of 1–11 ordinal-bound test attempts; 11 represents the approved F03-D plan, not an actual persistence test. A test may have zero model updates (ordinary test fixture), or one synthetic commit/update pair. A commit must carry the matching ordinal/session, unique record and positive symbolic durability, receipt and head propositions. No update without its pending commit; no duplicate, reordering, or update during cleanup. Pending/committed evidence survives failure.

Normal finish-work requires the entire plan complete, no active test and no pending commit. STOPPING blocks new work. CLEANUP expects a composite synthetic finish proof with no workload remaining, pipes closed, no pending operation, verified evidence and integrity. COMPLETED requires a timely, clean, complete plan, with no violations. HOLD and COMPLETED are absorbing. Physical cleanup and evidence validity are combined in the model's cleanup_verified flag; a rejected proof does not establish that physical processes remained. No recovery or resume protocol is implemented.

## Resource envelope and timing
Time is supplied as synthetic integer elapsed milliseconds from the admission attempt. At the exact deadline no work is admitted. Work limit 240000 ms; total 300000 ms; per-test limit 20000 ms; cleanup at most 60000 ms from the stopping event or detected deadline, whichever applies, bounded by total. Delayed observations cannot reset the original deadline. A fault cannot extend the cleanup window.

Each event requires a synthetic sample with 1–4 task entries, at most 128 MiB address space per entry, 512 MiB summed address space and 128 MiB aggregate evidence bytes. Entries conceptually include the supervisor, runner and descendants. Samples are current symbolic bounds, not actual enforcement or authenticated high-water observations. The model rejects invalid/missing samples; it cannot detect absent events or enforce a deadline without an external trustworthy clock and enforcement adapter.

## Static and executable verification
- Model imports only dataclasses and enum; no OS, networking, subprocess, SQLite or learner imports.
- Python 3.12.16 development container, `python3 -B -W error::ResourceWarning -m unittest -v`: 32/32 passed, no skips; no ResourceWarning reported.
- Direct `python3 -B model.py`: exit 2, hard refusal.
- Bounded state exploration: 29201 distinct symbolic states, 72952 edges, depth 8, 20234 frontier states. One-test initial state, 11-event finite alphabet, including valid/invalid transitions, deadline and over-limit witnesses. Completion and HOLD reachable; transition invariants checked across every explored edge. Frontier is nonempty: not exhaustive, not an unbounded proof. Unit tests separately exercise 11 ordinals, exact time boundaries, duplicate commit after skipped update-free test, fault cleanup and late deadline.
- No real SQLite tests, subprocesses initiated by model, bwrap, cgroups, mounts, quota tests, learner or environment interactions. Python development tests were executed in the available container, not the Debian target. No OS safety claims follow.

## Handover
Unpack the ZIP additively in a separate development directory/worktree after checking no path conflicts. Check the package manifest (`sha256sum -c research/ECA-01-EXP-G02-F07-F02-Source-Inventory-v0.1.0.sha256`). From `research/reference_models/exp01_g02_f07_f02` run the test command above with the available CPython 3.12.16 or 3.13.5 for local reproducibility. Direct refusal should return exit 2. Compare the local F07-F01 report and candidate source bindings; document discrepancies and stop on incompatibility. Do not copy model into a release path or use synthetic proofs as actual acknowledgments.

F07-F03 must define qualified platform adapters, evidence provenance, actual deadlines and bounded resource enforcement, including authenticated cleanup and handling of uninterruptible I/O. F03-D persistence and R02 full-session execution remain blocked. No infrastructure or release decision is conveyed.
