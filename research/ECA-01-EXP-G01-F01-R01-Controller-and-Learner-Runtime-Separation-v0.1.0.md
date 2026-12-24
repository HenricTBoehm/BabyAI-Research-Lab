# EXP-G01-F01-R01 – Controller and Learner Runtime Separation v0.1.0

2026-12-24 · **Development candidate – strict target qualification OPEN**

## 1. Owner scope and trigger

Owner: "Bitte Option B – EXP-G01-F01-R01 – Controller and Learner Runtime Separation implementieren und verifizieren. Keine Änderung der qualifizierten Baseline, keine Netzwerkverbindung, keine explorativen Lernläufe und keine Pilotfreigabe. 🙏🏻"

On the Dell Debian 13.7 target, F01's initial unittest import failed:
ModuleNotFoundError: No module named '_ctypes'. The confirmed target evidence:
libffi8 3.4.8-2 installed; libffi-dev and pkg-config absent; no ffi.h found
under /usr/include; no _ctypes extension under the qualified 3.12.16 prefix;
Debian system Python 3.13.5 successfully imports ctypes. Bubblewrap 0.12.0,
util-linux 2.41.5 and libseccomp2 2.6.0 are installed. Missing libffi headers
during the original build are a plausible explanation, not a reconstruction
of an unavailable build log. No missing package is installed or fetched.

The Owner chose option B: separate the controller from the future learner
runtime. This revision prepares and tests only the fixed F01 development
probe. The learner is NOT included, connected or executed. No seeds, ECA-01
pilot path, exploration, or external network connection. The qualified
baseline, original EXP-G01 and F01 source files and reports remain unchanged.
The new directory is additive.

## 2. Architecture and identity

| Role | Runtime | Responsibility |
|---|---|---|
| Host controller | exact Debian system CPython 3.13.5, resolved /usr/bin/python3.13, -I -S -B | Validate tool and platform prerequisites; stage trusted probe runtime; load libseccomp with ctypes; launch and supervise fixed development probe; validate evidence. |
| Isolated probe (candidate future learner-runtime family) | exact CPython 3.12.16 from ~/.local/opt/cpython-3.12.16, staged read-only as /runtime/bin/python3.12 | Fixed benign probe only; no ctypes required or staged. |
| Linux kernel | fresh namespaces, reduced UID/capabilities, readonly filesystem and seccomp | Enforce actual F01 boundaries. |

Controller's ctypes import is lazy and occurs only when creating the filter,
so the wrong-runtime CLI can refuse before importing the unavailable native
module. libseccomp is loaded by a fixed Debian library path. The root-owned,
non-group/world-writable system tool checks also cover the system interpreter
and libseccomp library. The controller must be non-root on x86_64 Linux; exact
CPython implementation, version, path and isolated/no-site/no-bytecode flags
are checked. There is no runtime CLI override, environment override of the
probe prefix, or fallback to the controller interpreter.

The probe prefix derives from the effective account's passwd home (real UID,
checked equal to effective UID), not the HOME environment. The selected
source files must resolve to regular files within the resolved existing
installation: bin/python3.12, os.py, encodings/*.py and the exact x86_64
_socket extension. There is no import of the controller's _socket or reliance
on its sys.executable/sysconfig for staging. The original F01 trusted ldd
dependency enumeration remains; only selected executable and extension are
passed to it. This requires a trusted local installed probe interpreter,
not arbitrary untrusted executables. No runtime is rebuilt or modified.

The staged interpreter checks CPython 3.12.16, sandbox executable and prefix,
exact minimal sys.path including the absent zip landmark, isolation flags,
and the actual _socket extension location before testing the boundaries.
Source hashes are measured before/after copying and after probe execution;
the staged root inventory is compared before/after, as is the outside canary.
The controller emits deterministic SHA-256 inventory digests (canonical
sorted lines: lowercase digest, two spaces, relative path, newline), file
counts, and individual executable and _socket digests. These are local
content observations, not proof against a hostile host administrator or
automatic comparison with an earlier qualified baseline manifest. The
notebook's binary hash must be compared with the relevant historical evidence
where available; this package never overwrites the baseline.

## 3. Preserved F01 controls

Original namespace/command construction, seccomp syscall allowlist,
resource limits, trusted dependency enumeration and unconditional launch()
refusal were compared by AST and are unchanged. The entire original F01
probe logic remains, with three new runtime identity predicates preceding it.
No relaxation of UID/GID, capabilities, no_new_privs, seccomp, private net
namespace, PID view, read-only root/proc, private 16 MiB tmpfs, or extra-FD
checks. The socket creation negative tests do not connect to any endpoint.
No actual learner, experience journal, world step, external service, network
connection or pilot. Same F01 limits (128 MiB RLIMIT_AS, 8 s CPU, 64 KiB
per-file RLIMIT, 0 core, 20 s subprocess timeout); same limitations of these
bounds. No protection claim against malicious host administration, arbitrary
learner code or compromised system/runtime. Host-side temporary artifacts are
not durable custody or experiential persistence.

Only exact --verify-development-only enables the fixed probe; all other
arguments and launch() deny. All 29 unique markers, completion and exit 0,
no unexpected stderr, and unchanged canary/inventories are required for PASS.
Missing or mismatched identity/dependencies/evidence stops, with no silent
retry or fallback. A strict PASS is evidence for the fixed probe on that
specific target only, not a release of EXP-G03 or closure of EXP-G02.

## 4. Verification

Development container Debian 13.7, Linux 6.18.64 x86_64, system CPython
3.13.5 and separate CPython 3.12.16, Bubblewrap 0.12.0, util-linux 2.41.5,
libseccomp.so.2. The notebook strict run remains OPEN.

| Check | Result |
|---|---|
| R01 contract tests (system 3.13.5) | 22/22 PASS, no skips, no ResourceWarning |
| Original F01 unchanged reference tests (container 3.12.16 with ctypes) | 12/12 PASS |
| Original EXP-G01 unchanged reference tests | 22/22 PASS |
| Original EXP-G01/F01 package file bytes | All original members byte-identical |
| Fixed kernel probe in container harness | 29/29 PASS |
| Strict R01 CLI in container | HOLD exit 2 – non-root mapped tool ownership |
| Wrong controller runtime (3.12.16) | HOLD exit 2 before ctypes/filter |
| CLI without explicit development-only argument | Refusal exit 2 |
| Strict Dell target probe | OPEN |

Harness caveat: this container maps system files to UID 65534 and its
existing CPython 3.12.16 resides under a different installation prefix.
Only in the local test harness, check_tools() was replaced with a no-op and
pinned_prefix() pointed at the container's existing trusted 3.12.16 prefix.
No other requirements, check_controller, stage verification, kernel setup,
probe, limits or report verification were bypassed. The strict CLI was
separately executed and correctly refused. Neither exception is in the
shipped CLI. Do not copy these harness modifications to the notebook.
The observed kernel result is limited to this harness and cannot close F01.

In the 22 contract tests, the selected-file and staging test uses a
synthetic prefix with _ctypes explicitly absent; the staged probe selection
contains no _ctypes. The actual probe only imports sys, os, errno and
_socket, and the staged root excludes ctypes. Wrong controller version,
non-system executable, flags, HOME spoof, missing _socket, escaped source,
inventory change, missing runtime marker and runtime override are tested.
The test fixture files are not Python executables and are never launched.

Container probe summary:
- source inventory 125 files; SHA-256 05bbd529fa375f93347466e2dd0902bbeee38fec8c44ca21017f0a20c4b7dcbc
- staged inventory 132 files; SHA-256 f429d59ea4fa13b11bf7e2af4f3bd55efb8ee7f1c35f696baae4da7434584370
- these are container-specific, not expected to match the notebook build.

Runtime and kernel markers:
- PASS environment-cleared
- PASS fork-denied
- PASS inet-socket-denied
- PASS namespace-cgroup
- PASS namespace-ipc
- PASS namespace-mnt
- PASS namespace-net
- PASS namespace-pid
- PASS namespace-user
- PASS namespace-uts
- PASS no-inherited-extra-fds
- PASS no-new-privs
- PASS outside-canary-invisible
- PASS pid-view-local
- PASS private-tmpfs-writable
- PASS probe-cpython-3.12.16
- PASS probe-minimal-import-path
- PASS probe-runtime-prefix
- PASS proc-readonly
- PASS resource-limits
- PASS root-readonly
- PASS runtime-readonly
- PASS scratch-present
- PASS scratch-tmpfs-bounded
- PASS seccomp-active
- PASS self-visible
- PASS unix-socket-denied
- PASS unprivileged-identity
- PASS zero-capabilities

## 5. Strict notebook reproduction – offline

Extract the additive package with unzip -n. From the repository:

    cd research/reference_models/exp01_g01_f01_r01
    /usr/bin/python3 --version
    "$HOME/.local/opt/cpython-3.12.16/bin/python3.12" --version
    /usr/bin/python3 -I -S -B -c 'import ctypes; print(ctypes.__file__)'
    /usr/bin/python3 -B -W error::ResourceWarning -m unittest -v
    /usr/bin/python3 -I -S -B -W error::ResourceWarning isolate.py --verify-development-only
    echo "$?"
    /usr/bin/python3 -I -S -B isolate.py
    echo "$?"
    "$HOME/.local/opt/cpython-3.12.16/bin/python3.12" -I -S -B isolate.py --verify-development-only
    echo "$?"

Expect 22 tests PASS, then all 29 distinct probe markers, the controller/probe
version line and inventory hashes, R01 DEVELOPMENT ISOLATION PROBE PASS;
EXP-G03 NOT AUTHORIZED, exit 0. The direct refusal and wrong-runtime refusal
must each return 2. If anything fails, stop and retain the output; do not
attempt sudo, disable isolation mechanisms, change the qualified interpreter,
use a harness override, install packages or connect to a network.

## 6. Disposition

- R01 implementation and contract tests: PASS in development scope.
- Kernel probe: PASS in disclosed container harness scope only.
- Original F01 strict target qualification: OPEN pending R01 on Dell.
- F02 experiential journal and F03 learner interface: OPEN.
- EXP-G02 integrated safety qualification: OPEN.
- EXP-G03 NOT AUTHORIZED, EXP-G04/G05 BLOCKED.
- PRQ-05 Seed Freeze v2 unchanged, OC01–OC12 OPEN, PRQ-07 HOLD,
  PRQ-10 HOLD-NOT-AUTHORIZED.
- No network connection for implementation/tests, no exploration, no actual
  learner, no package installation, no change to qualified baseline,
  no Git publication and no pilot authorization.

## 7. SHA-256 candidate sources

```text
bcbb868f12831bb1e093f4ae724c1df1242d1a44966e77bef24701712856e1b6  research/reference_models/exp01_g01_f01_r01/isolate.py
c30daf5e425cdd060f1aaf0e0b91e6cf20ca2ba6edf465c659261791bdb1c7c6  research/reference_models/exp01_g01_f01_r01/probe.py
75df2d76bb60b4e1f99dfe7994d71d18ed6ffb7acdabf71222cf876e60f8c842  research/reference_models/exp01_g01_f01_r01/test_isolate.py
```
