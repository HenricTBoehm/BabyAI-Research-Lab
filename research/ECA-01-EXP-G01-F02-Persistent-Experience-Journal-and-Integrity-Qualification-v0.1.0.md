# EXP-G01-F02 – Persistent Experience Journal and Integrity Qualification v0.1.0

2026-12-24 · **Development candidate – synthetic tests PASS; target reproduction OPEN**

## 1. Authorization and scope

Owner: "Bitte EXP-G01-F02 – Persistent Experience Journal and Integrity Qualification implementieren und verifizieren. Ausschließlich synthetische Entwicklungstests, keine explorativen Lernläufe, keine Netzwerkverbindung und keine Pilotfreigabe. 🙏🏻"

This package adds a standalone controller-side local persistence reference
model in research/reference_models/exp01_g01_f02. It contains no learner,
world-transition invocation, RNG, seed or pilot configuration, network
library, or execution adapter. All records used here are explicitly synthetic
test input strings. No actual learning trajectory, environment interaction,
model update, or ECA-01 experiment occurs.

F01/R01 is the previously tested fixed isolation probe, not a fully qualified
arbitrary learner sandbox. F02 does not change it, attach a real learner,
or expose a writable host directory inside that sandbox. The journal is
intended to remain controller-private, outside the later isolated learner.
Actual interprocess integration is a separate F03/G02 task. No production
source or historical package was modified. No Git operation or pilot release.

## 2. Local persistence model

The development journal has exactly two types of local persistent evidence:
a SQLite database and a separate directory of per-record receipt files.
A fresh, user-owned private root (0700) must be created below an existing
private parent; the database and receipts are private regular single-link
files (0600). Existing roots are never adopted or overwritten. The caller
is responsible for choosing an exclusively assigned private location outside
the checkout; the delivered CLI cannot create or run a journal. Tests use
fresh TemporaryDirectory locations outside the checkout; fixture artifacts
are removed only by the surrounding test harness after inspection.

There is one trusted writer object bound to the creating PID and thread.
No writer restart/reattachment interface exists. A read-only audit is
supported on quiescent evidence from this single-writer model; concurrent
or adversarial host manipulation is outside scope.

The manifest binds a reserved *textual synthetic* session label matching
EXP-F02-SYNTHETIC-[A-Z0-9-]{1,48}, schema identity, literal scope
SYNTHETIC-DEVELOPMENT-ONLY, and 64-record ceiling. This is not a real run ID,
a seed, or a reservation of the prospective EXP-01 numeric seed namespace.
No ECA-01 input or store is accessed.

SQLite application_id, user_version, exact schema and metadata are checked.
SQLite uses DELETE rollback journals and synchronous=EXTRA, a bounded page
count, explicit BEGIN IMMEDIATE/COMMIT and rollback on exception. Connection
setup failures and context exit close connections (including BaseException
during setup). Directory fsync is used for fresh root/database/receipt
creation and receipt persistence; receipt file fsync precedes directory
fsync. Storage hardware and filesystem must honor sync semantics. The tests
demonstrate process-crash behavior on the current system, not power-loss
durability under all hardware/filesystem failures.

## 3. Record and phase identity

Canonical JSON: sorted keys, compact separators, ASCII escaping, no nonfinite
values. SHA-256 binds canonical contents. Distinct domain strings separate
genesis, intent and commit.

- Manifest digest M = H(manifest).
- Initial head H0 = H(["F02-GENESIS", manifest]).
- Intent at ordinal n includes M, n, prior head, allowed action, visible
  before-symbol, and identity H(["F02-INTENT", M, n, prior, action, before]).
- Outcome payload contains the exact intent and allowed after-symbol.
- Record head Hn = H(["F02-COMMIT", payload]).
- Detached receipt includes the same payload/head, schema and scope; exact
  canonical bytes plus newline, named by ordinal.

A receipt is local evidence of the confirmed synthetic record only. It
provides no learner-release token, proof of a real world transition, or
operational authorization. The old symbolic guard's hash domain and symbolic
receipt classes are intentionally not silently replaced or cast to actual
receipts; F03 must explicitly qualify any adapter. No actual model update exists
in F02.

## 4. Ordered persistence and fail-closed semantics

| Phase | Durable effect | Authorization/knowledge |
|---|---|---|
| Fresh journal | metadata and genesis | zero records |
| prepare | pending intent committed | no confirmed record |
| confirm, DB transaction | experience row committed, pending remains | commit may have occurred, no returned receipt |
| receipt file creation/write/fsync | exclusive receipt bytes, directory synced | pending still remains |
| final DB transaction | pending cleared only after prefix+receipt verification | locally complete data |
| final read-only verification | exact record, receipts and head verified | return local receipt only to current trusted caller |

The database and detached receipt are not one atomic multi-file transaction.
The durable pending intent makes the gap explicit. It is not deleted on
failure or interrupted confirmation. An uncertain or failed operation poisons
the writer (including BaseException); no automatic retry, next intent or
restart writer. A failed initialization leaves its root intact and cannot be
rerun into the same root. An exclusive receipt can remain truncated; it is
not repaired, overwritten or removed by the journal.

If a process dies after finalization but before returning the receipt, the
stored evidence can be complete even though the caller did not receive a
confirmation. A clean forensic audit verifies local content, not whether an
acknowledgment was delivered or a learner updated. No automatic replay to
a learner is available. Interruptions before a durable intent is written may
leave no pending marker; in-memory writer is poisoned on exceptions; after
process death no existing-root writer can be reopened.

## 5. Audit and integrity boundary

Read-only audit first rejects missing or unexpected artifacts, including
SQLite sidecars; it opens the database using SQLite mode=ro&immutable=1 and
query_only=ON only on quiescent evidence. Immutable mode is specifically
used to avoid sidecar writes and not to recover a hot journal. There is no
automatic SQLite recovery, journal deletion, mutation, repair or promotion
on audit. Audit validates database integrity, exact schema and manifest,
sequential unique record ordinals, canonical intent/outcome/hash chain,
exact detached receipt bytes and complete receipt set. Any pending intent
returns HOLD and exposes no records as a verified result, even if an earlier
prefix remains intact. Original artifacts remain for forensic analysis.

Local bounds: at most 64 records, SQLite main database <=1 MiB, each detached
receipt <=4096 bytes, and at most 64 receipt files. These are development
limits, not the actual future EXP-01 runtime budget, cgroup quota or
aggregate storage guarantee including transient journal sidecars.

The two evidence types are under the same local operator/host trust boundary.
A consistent rewrite or rollback of both may pass absent a trusted external
anchor; hashes are not signatures/authentication, and the receipt files are
not independently administered. An optional caller-supplied expected-head
digest detects a discrepancy relative to that supplied anchor, but does not
prove that it is the latest or independently trusted. A test demonstrates
both the undetected joint rollback without anchor and detection with a
newer anchor. No defense is claimed against privileged operator tampering,
race attacks, compromised kernel, concurrent writers, or hostile filesystem.
The target path, provenance of the expected head, actual distribution and
enforcement of filesystem permissions, custody and recovery policy remain
separate integration/qualification tasks. No PRQ-07 requirement is fulfilled
by this local journal.

## 6. Synthetic verification

Local development environment: Debian 13.7 x86_64, CPython 3.13.5 system
runtime with SQLite 3.46.1, CPython 3.12.16 container runtime with SQLite
3.55.0 (not assumed identical to the Dell build).

| Check | Result |
|---|---|
| F02 tests, system CPython 3.13.5 | 41/41 PASS, no skips, no ResourceWarning |
| F02 tests, CPython 3.12.16 | 41/41 PASS, no skips, no ResourceWarning |
| Actual abrupt process termination using os._exit | 10 boundary subcases per suite, all PASS |
| Unmodified EXP-G01 tests | 22/22 PASS |
| Unmodified F01 tests (container 3.12 with ctypes) | 12/12 PASS |
| Unmodified F01-R01 tests (system 3.13) | 22/22 PASS |
| Prior three package source inventories | all 13 original members byte-identical |
| Direct CLI refusal | exit 2, EXP-G03 NOT AUTHORIZED |
| Dell strict local F02 reproduction | OPEN |

Test categories: creation/exclusive paths and identity; manifest/genesis;
durable intent not counted; local receipt after close; synthetic multi-record
hash chain and 64-record bound; invalid actions/outcomes and forged or duplicate
intent/receipt; foreign thread; failed setup; interruption; partial receipt
write and fsync failure; missing/extra/tampered receipts; tampered SQLite row,
head, metadata and schema; symlink/hardlink/private-directory restrictions;
oversized artifacts; sidecar preservation; no mutation on audit; joint rollback
and optional anchor. All test inputs are fabricated and do not call the
environment. The 64-record test constructs repeated independent synthetic
persistence inputs, not an actual trajectory. No exploration performed.

Crash tests execute separate short-lived Python processes with synthetic
journal writes and force os._exit(73) at each named checkpoint.
Eight pre-finalization boundaries must audit HOLD without exposing records:
intent-before-commit, intent-after-commit, experience-before-commit,
experience-after-commit, receipt-created, receipt-written-before-sync,
receipt-after-sync, finalize-before-commit. Two post-finalization boundaries
(finalize-after-commit and before-return) must verify complete local data,
but no receipt was delivered to the abruptly terminated process's caller.
For all ten, pre/post audit file content hashes match and a replacement writer
is refused. These are process crashes, not simulated power cuts.

## 7. Notebook reproduction (offline)

From the repository after unzip -n of the additive package:

    cd research/reference_models/exp01_g01_f02
    /usr/bin/python3 -B -c 'import sys,sqlite3; print(sys.version.split()[0],sqlite3.sqlite_version)'
    /usr/bin/python3 -B -W error::ResourceWarning -m unittest -v
    echo "$?"
    PY="$HOME/.local/opt/cpython-3.12.16/bin/python3.12"
    "$PY" -B -c 'import sys,sqlite3; print(sys.version.split()[0],sqlite3.sqlite_version)'
    "$PY" -B -W error::ResourceWarning -m unittest -v
    echo "$?"
    /usr/bin/python3 -B journal.py
    echo "$?"

Expected 41/41 on each runtime, both exit 0; direct CLI exit 2. System 3.13.5
is the intended controller runtime; the 3.12.16 run is additional regression,
not a decision to expose persistence inside the learner. Tests write only
disposable private temporary journals and use no network; no packages required
beyond existing Python stdlib/SQLite. Stop and record any deviation; do not
correct by weakening durability or integrity checks. No change to a previous
qualified baseline or seed register.

## 8. Disposition

- EXP-G01-F01: target-qualified fixed development probe per Owner's report;
  broader integrated isolation remains to be qualified.
- EXP-G01-F02: synthetic development implementation/test PASS; Dell F02
  reproduction and integrated qualification remain OPEN.
- F03: protected learner interface and experiential model OPEN. Requires
  explicit mapping between journal receipt, kernel/IPC boundary, guard/model
  update, and exact replay; neither receipt nor audit grants learning.
- EXP-G02: OPEN.
- EXP-G03: NOT AUTHORIZED; EXP-G04/G05 BLOCKED.
- PRQ-05 Seed Freeze v2 unchanged, OC01–OC12 OPEN, PRQ-07 HOLD,
  PRQ-10 HOLD-NOT-AUTHORIZED.
- No exploration, network connection for implementation/test, pilot, custody
  change, release, or Git publication.

## 9. Candidate source SHA-256 inventory

```text
4cdf2bce418a0a8d0e5b1d92dfa6ea7802c4cde377583ab7c16299da7b92a60d  research/reference_models/exp01_g01_f02/journal.py
f4d9ebefecaa6cf43372bfbcda8d2efe4e18f65354fbe43a6730fe6453545ed6  research/reference_models/exp01_g01_f02/test_journal.py
```
