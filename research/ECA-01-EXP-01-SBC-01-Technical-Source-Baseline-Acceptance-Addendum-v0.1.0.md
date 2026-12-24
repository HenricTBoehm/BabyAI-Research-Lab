# EXP-01 — SBC-01 Technical Source Baseline Acceptance Addendum

**Owner decision (htb):** Accepted for the demonstrated technical
development scope through EXP-G02-F05-R01. **SBC-01 remains PARTIAL
for full historical reproducibility.**

This addendum records the owner's acceptance of the provenance, integrity
and executable offline regression matrix in the
[SBC-01 qualification report](ECA-01-EXP-01-SBC-01-Source-Baseline-Consolidation-v0.1.0.md)
and the [source inventory](ECA-01-EXP-01-SBC-01-Source-Inventory-v0.1.0.sha256).
The accepted evidence comprises 468 passing EXP tests across 18 suites and
129/129 passing ECA-01 baseline tests on each of CPython 3.12.16 and
3.13.5. This is a decision on the existing evidence.

## Accepted limitations

1. The historical EXP-G01-F01 suite on CPython 3.12.16 remains
   **BLOCKED – MISSING `_ctypes`**. The suite did not start. The
   EXP-G01-F01-R01 controller result does not change this status.
2. The owner accepts the single `git diff --cached --check` diagnostic
   `research/reference_models/exp01_g01_f03/controller.py:177: new blank line at EOF.`
   for the byte-identical original with SHA-256
   `6aa35757407d9306490fe896c3c0b6f4cbddddede0b33486a79da182e6549508`.
   The exit status remains 2. The exception applies solely to that
   diagnostic on that file at those bytes; the whitespace check remains
   fully enabled.

## Commit preparation and authority

The prepared change is additive against pinned `origin/main`,
`7912037dd65a79ff20c6f979a0c8a606ec5cb101`. It contains the 54 inventoried
EXP files, the qualification report, the source inventory and this
addendum. The qualified ECA-01 candidate
`32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485` and merge
`97547a09ee88794bb36c8191cddf3f94238ae2be` share tree
`4dec0a8cebb2a45ba044843952cdab0f1d7cefa7`. Their 66 baseline paths,
including Seed Freeze v2 and the release guards, retain their blobs and
modes. The original sources, source bindings, Python installations and
historical evidence are preserved. Private raw evidence stays outside Git.

The owner authorizes commit preparation only. R02 remains excluded.
**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
The acceptance conveys no exploration or pilot release authority.
