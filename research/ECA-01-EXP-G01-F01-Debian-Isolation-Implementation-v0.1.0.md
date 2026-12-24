# EXP-G01-F01 – Process, network and filesystem isolation under Debian v0.1.0

2026-12-24 · **Development candidate – target qualification OPEN**

## 1. Scope

Owner request: "Bitte EXP-G01-F01 – Prozess-, Netzwerk- und Dateisystemisolation unter Debian implementieren und verifizieren. Ausschließlich Entwicklungstests, keine explorativen Lernläufe, keine Netzwerkverbindung und keine Pilotfreigabe. 🙏🏻"

This package adds a standalone Python 3.12.16 development verifier under
research/reference_models/exp01_g01_f01. It neither alters EXP-G01's symbolic
guard/fixture nor imports or executes any ECA-01 or learner code. It does not
create seeds, perform any environment transition, register a run, or open a
network connection. No privileged commands, package installation, infrastructure
provisioning or Git mutation were performed. The only payload is the fixed
benign probe.py. No API accepts a learner, command, arbitrary executable,
network destination, seed, pilot data or user-provided mount.

## 2. Mechanism and trust boundary

A Python host-side verifier requires non-root x86_64 Linux and exactly CPython
3.12.16. Root-owned, non-group/world-writable system executable paths and
ancestors are required; setuid/setgid executable modes are rejected. The
operator must use a trusted Debian installation and a trusted local CPython
build. This is not a defense against a malicious host administrator, a
compromised kernel/runtime, or an operator mutating the reference implementation.

The outer util-linux unshare invocation **always** creates a fresh user and
network namespace. The inner Bubblewrap instance inherits that fresh network
namespace (it does not rejoin the host network). This deliberate two-stage
architecture avoids Bubblewrap's automatic loopback configuration in environments
where NETLINK_ROUTE socket creation is forbidden. There is no optional switch,
no try-mode, and no fallback to host execution. Bubblewrap creates separate
user, mount, PID, IPC, UTS and cgroup namespaces and disables further user
namespace creation. The probe verifies seven namespace identities differ from
the calling process. It runs with UID/GID 65534, all capability sets zero,
no_new_privs and active seccomp. It is PID 1 in the inner namespace. No host
process view, devices, shell, host home, project checkout, or broad /usr or /lib
tree is mounted.

Minimal read-only root staged privately: fixed executable, own CPython
encodings and os.py landmark, _socket extension (solely for socket-creation
denial tests), and the specifically enumerated ELF dependencies of the trusted
local interpreter and extension. ldd is called only on these trusted binaries;
unresolved/nonstandard dependency paths stop. The root and proc are mounted
read-only. A new 16 MiB private tmpfs /scratch holds disposable synthetic data.
No host data/output directory is mounted. A host-side synthetic canary outside
the root must be invisible and unchanged; the staged file hashes must remain
unchanged. Stage and synthetic outputs are removed by TemporaryDirectory on
normal completion; this is not durable evidence custody. The proc mount is
limited to the isolated PID namespace. The environment is cleared apart from
explicit LC_ALL, LD_LIBRARY_PATH and sandbox-generated PWD. The probe verifies
that only descriptors 0, 1, 2 are live.

A libseccomp-generated classic BPF filter defaults to EPERM; only fixed
listed system calls needed for startup and the probe are allowed. Socket
creation (AF_INET and AF_UNIX), fork/clone, connect, namespace changes, mounting,
ptrace, io_uring and other unlisted calls are denied. No connect, listen,
send, DNS or external address is invoked. Socket tests request creation only,
expect EPERM, and close an unexpected unconnected socket before stopping.
The fork negative test exits immediately in the unexpected child if the
filter fails. execve is required for initial interpreter execution; this
is not a general-purpose hardened arbitrary-code execution service. The
fixed root has no shell. No untrusted learner code is admitted.

Development-only caps (not an EXP-G03 budget): 128 MiB RLIMIT_AS (virtual
address space, not measured RSS), 8 s CPU time, 64 KiB maximum size per
regular file, zero core size, 16 MiB private tmpfs and 20 s host subprocess
timeout. The child checks the four inherited RLIMITs and tmpfs bound.
These are not a cgroup memory/CPU quota, aggregate output cap, or complete
future watchdog/recovery contract. stdout/stderr are temporary regular files
subject to RLIMIT_FSIZE. The CLI is single-threaded; preexec_fn sets the limits.
The monitor uses --die-with-parent and subprocess timeout; abrupt host death
and broader lifecycle fault injection remain open.

## 3. Fail-closed policy

Only the exact --verify-development-only CLI argument permits the fixed
probe. All other arguments, even asserted approval, return exit 2.
launch() always denies independently of its arguments. The verifier
returns exit 2 for a missing requirement, setup error, timeout, nonzero
child status, missing/duplicate/unexpected probe evidence, unexpected stderr
or changed staged/canary contents. No automatic alternate backend or retry;
no loosening of kernel or tool policy. Unexpected unhandled errors likewise
cannot return a successful qualification. No gate is changed by a PASS line.

## 4. Verification evidence

Development container: Debian 13.7, Linux 6.18.64 x86_64, CPython 3.12.16,
Bubblewrap 0.12.0, util-linux 2.41.5, libseccomp.so.2 available.
The container image maps system file ownership to UID 65534 and does not
expose the normal Debian package database for these tools. This is not the
Dell notebook environment.

| Check | Result |
|---|---|
| New isolated contract tests, Python 3.12.16 | 12/12 PASS, no skips, no ResourceWarning |
| Unmodified EXP-G01 symbolic tests | 22/22 PASS, no skips |
| Full fixed kernel probe, development-only image ownership exception noted below | 26/26 PASS |
| Strict production-shaped development CLI in container | HOLD, exit 2 (root ownership requirement) |
| CLI without development argument | HOLD, exit 2 |
| Notebook exact target end-to-end run | OPEN |

The direct original Bubblewrap network namespace setup had failed with
NETLINK_ROUTE socket creation EPERM. The implemented architecture instead
creates a fresh network namespace using unshare *before* starting Bubblewrap.
This is not a failure fallback; it is the unconditional construction.
The actual fixed probe passed all 26 evidence markers on the container with
a **test-harness-only bypass of check_tools()** to accommodate image-mapped
ownership. All other requirements, actual namespaces, mounts, capabilities,
no_new_privs, seccomp, resource limits, child and report checks remained active.
That development-only override is not included in the shipped CLI and must
not be used on the notebook. The strict container CLI correctly refused.
No overall F01 target PASS is asserted.

Actual kernel probe markers:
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

## 5. Debian target reproduction (no network)

From the repository, after extracting this additive package with unzip -n:

    cd research/reference_models/exp01_g01_f01
    dpkg-query -W bubblewrap util-linux libseccomp2
    /usr/bin/bwrap --version
    /usr/bin/unshare --version
    PY="$HOME/.local/opt/cpython-3.12.16/bin/python3.12"
    "$PY" --version
    "$PY" -B -W error::ResourceWarning -m unittest -v
    "$PY" -I -B -W error::ResourceWarning isolate.py --verify-development-only
    echo "$?"
    "$PY" -I -B isolate.py
    echo "$?"

Prerequisites must be present already. If unavailable, stop and document
missing versions/capabilities; no apt update/install/download, sudo,
sysctl alteration, disabling AppArmor or weakening sandbox flags.
A strict target PASS requires all 26 markers, exact terminal development
message, exit 0 and absence of unexpected diagnostics. The direct refusal
must return 2. Record OS, kernel, CPython, tool versions, source hashes and
complete output privately. Any deviation leaves F01 OPEN. A successful
probe demonstrates the tested fixed boundaries on the specific target only,
not arbitrary adversarial code isolation or a qualified learner runtime.

## 6. Disposition and next steps

- F01: implementation prepared; contract tests passed; container kernel probe
  passed in explicitly limited harness; strict Debian notebook qualification OPEN.
- F02: persistent experiential journal OPEN.
- F03: authenticated limited learner interface and allowed runtime OPEN;
  requires a separate threat model, staged runtime and syscall review,
  supervised lifetime, input validation, evidence and resource review.
- EXP-G02: integrated safety qualification OPEN.
- EXP-G03: NOT AUTHORIZED. EXP-G04/G05 BLOCKED.
- PRQ-05 Seed Freeze v2 unchanged, OC01–OC12 OPEN, PRQ-07 HOLD,
  PRQ-10 HOLD-NOT-AUTHORIZED.
- No exploratory learning, pilot execution or pilot authorization.

## 7. SHA-256 source inventory

```text
7b054a38496fa220d6af066d3562388cb2f8fce704c702e3c18abc84a25024f8  research/reference_models/exp01_g01_f01/isolate.py
b33b6b585a04b6d4e26a2a08e535836ff12d69635bde2f82ae818bdce0d38986  research/reference_models/exp01_g01_f01/probe.py
43a46a0dc73eded5b13adb3e29c444eb144b8b94e60a342c3b47789362ff5ed7  research/reference_models/exp01_g01_f01/test_isolate.py
```
