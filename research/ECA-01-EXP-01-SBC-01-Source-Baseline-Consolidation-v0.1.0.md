# EXP-01 — Source Baseline Consolidation (SBC-01)

**Scope:** documentary and technical consolidation through EXP-G02-F05-R01,
with the prospectively approved SBC-01-R01 runtime-aware test matrix.
**Disposition: PARTIAL.** The executable regression matrix passed.
Historical EXP-G01-F01 reproducibility remains blocked, and the additive
diff did not pass the whitespace check.

Worktree `BabyAI-Research-Lab-SBC01`, branch
`feature/exp01-source-baseline-consolidation`, bound to
`7912037dd65a79ff20c6f979a0c8a606ec5cb101` (`origin/main`).
The [development status ledger](ECA-01-EXP-01-Development-Status-Consolidation-2026-12-24-v0.1.0.md)
and [pinned R01 target evidence and handover](ECA-01-EXP-G02-F05-R01-Target-and-R02-Development-Handover-v0.1.0.md)
were read from that binding. Only existing synthetic offline unit tests
were authorized for execution.

## 1. Archive and source binding

The 12 original packages are listed by exact filename. The first six
were recovered from the owner's Library; their SHA-256 values and the
work order all matched the supplied `SHA256SUMS` (7/7). The other six
were already present; their SHA-256 values below are local measurements
with member-level binding to the source worktree. The recovery ZIP
`ECA-01-EXP-01-SBC-01_Original_Package_Recovery_v0.1.0.zip` is a container:
its eight members match the six recovered originals, work order and
checksum file byte for byte. It adds no original package.

| Original package | SHA-256 | Members |
|---|---|---:|
| `ECA-01-EXP-G01_Development_Package_v0.1.0.zip` | `011fc355110dc90a27ff303b48442a6248db6bad5d616e172e2c6a334f101fad` | 5 |
| `ECA-01-EXP-G01-F01_Debian_Isolation_Development_Package_v0.1.0.zip` | `ab0433e1c5aab8d3f58e09c1bd53ed994321b8db85d258e4b3bd64da639600aa` | 4 |
| `ECA-01-EXP-G01-F01-R01_Runtime_Separation_Development_Package_v0.1.0.zip` | `759d08bf8b94562a16e7c6a876478383e0c1c1b2c1f3b223551365d920fc8084` | 4 |
| `ECA-01-EXP-G01-F02_Persistent_Experience_Journal_Development_Package_v0.1.0.zip` | `158095eeaa446954a37899c5361d751ed79fd67e20404a9d53928554b9f1f17e` | 3 |
| `ECA-01-EXP-G01-F03_Protected_Learner_Development_Package_v0.1.0.zip` | `dd18358f1cc3ee2079eab797966489c0eec71fa2e72803d3e59b537563c572fc` | 4 |
| `ECA-01-EXP-G02-F01_Isolated_Learner_Process_Development_Package_v0.1.0.zip` | `bf50150355535ee89bf3a4bb0eb9293b47f281057dd55f6b49e59b1e777a9788` | 4 |
| `ECA-01-EXP-G02-F01-R01_Dependency_Discovery_Development_Package_v0.1.0.zip` | `e3c6bf86461e491ab3805a6c9e040665de335adc68796cca723a848a25e59581` | 3 |
| `ECA-01-EXP-G02-F02_Bounded_Communication_Development_Package_v0.1.0.zip` | `a8d7360b1ddce478d0396128d38ce69237d29d27c086167e6fe69bd59eb9de53` | 6 |
| `ECA-01-EXP-G02-F03_Commit_Bound_Learning_Development_Package_v0.1.0.zip` | `29d45bf6663eaba0521701ecbf788b8504d909df345f085adb0666e3c481f230` | 6 |
| `ECA-01-EXP-G02-F04-AB_Safety_and_Model_Persistence_Development_Package_v0.1.0.zip` | `36e2eef915b51f8f4eb022bf80600141d0d0bfebbe998e748ba99c7e46d4db74` | 6 |
| `ECA-01-EXP-G02-F05_Final_Protected_Exploration_Readiness_Review_v0.1.0.zip` | `8a341530662b1a6c28b8fc49a0522452607add44770642204f3ca43060e620ea` | 4 |
| `ECA-01-EXP-G02-F05-R01_Bounded_Multi_Step_Development_Package_v0.1.0.zip` | `d04d79ca829bb4c4131dba2737f488d43a4a6c8f5e228a4af2e62d1fdd4be17f` | 5 |

All 54 archive members had safe relative paths and regular-file entries,
with no duplicate paths within or across the packages. All matched the
read-only original worktree byte for byte. The historic F05 inventory
matches exactly the first 31 Python files, including their SHA-256
values. The separate F05-R01 package adds four Python files and a
development report. All 34 transitive source-pin declarations were
checked against the corresponding source bytes without importing the
candidate modules for that check. The G01 archive matches all five blobs
in `51f6ad2dcc3c86d94f0d5a94a0ba084987e41ff9`: the three Python files
and preparation report explicitly bound by the implementation report,
plus the implementation report itself.

Three local-only target reports were checked separately:

- G01-F01-R01: the pinned status ledger corroborates the reported target
  counts. The controller binary, learner binary and `_socket` digests
  match the locally available files. The report's two aggregate
  inventories are labelled reconstructions; the full historical stdout
  was unavailable.
- G01-F03: the status ledger corroborates both 32-test reports, and the
  F02/F03 candidate hashes match the package sources and F03 journal pin.
  The separate strict F02 Dell target evidence remains open.
- G02-F05-R01: all seven evidence digests match the pinned handover.
  The handover and the local target report derive from the same
  operator-provided evidence.

The recovered F04-A/B original transcript hashes to
`e9f3334f0475e951aa63f322edc63cd3da5a11e6374c07b9febd94f01f34b73d`,
the digest cited by the F04-A/B target report in the F05 review ZIP.
The transcript contains all 15 evidence digests quoted there, the
23-test result and the final synthetic-development PASS marker.

The [SBC-01 source inventory](ECA-01-EXP-01-SBC-01-Source-Inventory-v0.1.0.sha256)
binds 54 selected files: 35 Python files, 18 Markdown reports and the
historical F05 source inventory. The selection includes the three
local-only target reports above. Two packaged target reports (G02-F03
and G02-F04-A/B) contain private evidence locations, and the packaged
F05 local regression summary is generated evidence; these three
byte-verified members remain outside Git. The new inventory lists
sorted relative paths and excludes itself, this report and generated
run evidence. Raw transcripts, original archives, runtime files, seeds,
journals, receipts and logs are outside the positive list. The original
worktree is unchanged. No R02 source or diagnostics were selected.

## 2. Runtime-aware offline regression

Each suite used a separate process under
`unshare --user --map-root-user --net` with no host network interface.
The EXP command was
`<python> -B -W error::ResourceWarning -m unittest -v` in its model
directory, bounded to 90 seconds per suite. ECA-01 used
`PYTHONPATH=src PYTHONNOUSERSITE=1 PYTHONTRACEMALLOC=1 <python> -B -W error::ResourceWarning -m unittest discover -s tests -v`,
bounded to 600 seconds per suite. Temporary data and raw logs were
kept in a private directory outside the worktrees. The System CPython
3.13.5 binary and local CPython 3.12.16 binary match the SHA-256 values
recorded in the G01-F01-R01 Debian target report. Both installations and
all source bytes were preserved.

| Component / suite | CPython 3.12.16 | CPython 3.13.5 |
|---|---|---|
| EXP-G01 | 22/22, exit 0 | — |
| EXP-G01-F01, historical | **BLOCKED – MISSING `_ctypes`**; import preflight exit 1, suite not started | — |
| EXP-G01-F01-R01 | — (learner runtime for the documented probe; controller suite on 3.13.5) | 22/22, exit 0 |
| EXP-G01-F02 | 41/41, exit 0 | 41/41, exit 0 |
| EXP-G01-F03 | 32/32, exit 0 | 32/32, exit 0 |
| EXP-G02-F01 | 14/14, exit 0 | 14/14, exit 0 |
| EXP-G02-F01-R01 | 16/16, exit 0 | 16/16, exit 0 |
| EXP-G02-F02 | 28/28, exit 0 | 28/28, exit 0 |
| EXP-G02-F03 | 29/29, exit 0 | 29/29, exit 0 |
| EXP-G02-F04-A/B | 23/23, exit 0 | 23/23, exit 0 |
| EXP-G02-F05-R01 | 29/29, exit 0 | 29/29, exit 0 |
| ECA-01 root baseline suite | 129/129, exit 0 (436.336 s) | 129/129, exit 0 (353.134 s) |

All 18 executable EXP suites passed: 468 tests across both interpreter
assignments, zero skips and no reported `ResourceWarning`. An em dash
denotes a runtime outside the assigned unit-test matrix. The historical
F01 suite remains unreproduced on the qualified local 3.12.16 prefix.
It imports `ctypes` on startup, while the F01-R01 split specifies system
3.13.5 for the host controller and 3.12.16 for the isolated probe, where
`_ctypes` is not required. The F01-R01 controller unit-test result
applies to that split and does not replace the historical F01 result.
Both ECA-01 runs also had zero skips and no reported `ResourceWarning`.
After execution, the selected source inventory, private provenance
inventory and recovered transcript checksums were verified again.

Reported Debian target and integration results remain historical.
No live controller verification, learner session, exploration or PRQ-07
bounded state-space exploration suite was run. There is no new evidence
for target isolation, aggregate limits, independent custody, or
scientific/operational readiness. EXP-G02 remains HOLD, EXP-G03 remains
NOT AUTHORIZED, PRQ-07 remains HOLD with OC01–OC12 OPEN, and PRQ-10
remains HOLD-NOT-AUTHORIZED. The F05 review retains RR01/RR06/RR07/RR09/RR10
as PARTIAL and RR04/RR11 as OPEN; only a separate decision can advance
those obligations.

## 3. Additive diff and disposition

All 66 qualified ECA-01 baseline paths and all 80 paths in pinned main
match their historical blobs and modes. This includes Seed Freeze v2,
the historical evidence and release guards. An isolated Git index verified
that the positive list and the two new SBC-01 documents contain 56
additions only. `git diff --cached --check` in that index returned exit 2
for one diagnostic: `research/reference_models/exp01_g01_f03/controller.py:177:
new blank line at EOF.` The blank line is present in the recovered
original, the historical F05 inventory source and the pinned F03
candidate. The file remains byte-identical. The real index remains
unstaged because the diff check did not pass.
