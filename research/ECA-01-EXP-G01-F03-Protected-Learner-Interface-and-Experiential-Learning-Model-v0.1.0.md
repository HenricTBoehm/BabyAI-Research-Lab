# EXP-G01-F03 – Protected Learner Interface and Experiential Learning Model v0.1.0

2026-12-24 · **Development candidate – synthetic tests PASS; target reproduction and integration OPEN**

## 1. Owner scope

Owner: "Bitte EXP-G01-F03 – Geschützte Learner-Schnittstelle und erfahrungsbasiertes Lernmodell implementieren und verifizieren. Nur synthetische Entwicklungstests, keine explorativen Lernläufe, keine Netzwerkverbindung und keine Pilotfreigabe. 🙏🏻"

This package adds an isolated source area research/reference_models/exp01_g01_f03.
It contains a pure finite predictor and action proposal rule, bounded canonical
byte-message protocol, controller-side synthetic adapter to the exact F02
journal, and tests. No environment implementation or transition function is
imported, no environment actions are dispatched, no actual learner loop,
seeds, RNG, LLM, pretraining, external reward, network connection or ECA-01
pilot path. Synthetic tests supply fixed before/after symbols directly.
They exercise learning arithmetic and persistence gates, not exploration.

No existing ECA-01 or EXP source is changed. F02 is required as a sibling
module and not duplicated by this package. The controller checks its exact
SHA-256 before compiling/evaluating those known local source bytes (no
untrusted bytecode or arbitrary module path). The direct CLI refuses before
loading dependencies. Source hash identity is not an independent authorization.

## 2. Mathematical reference model

Observation alphabet O = (plain, marked, textured); action alphabet
A = (observe, explore, switch), matching the EXP-W0 candidate's visible
schema only. No private world state or transition table is used.
The prediction model is first-order on observable pairs (o,a), not a claim
that this partially observed process is Markov or fully identifiable.

For each of 3 x 3 observation/action contexts, keep three positive integer
Dirichlet pseudocounts alpha(o,a,z), initially (1,1,1). These are declared
symmetric prior pseudocounts, not experience, pretraining, or learned weights.

p(z | o,a) = alpha(o,a,z) / sum_z' alpha(o,a,z').

For a confirmed outcome y, compute the pre-update Brier loss

L = sum_z (p(z | o,a) - 1[z=y])^2,

then increment only alpha(o,a,y) by 1. Losses are computed BEFORE fitting
this same outcome; the post-update prediction is diagnostic only. Store
the four most recent prequential losses per context/action. All arithmetic
uses exact rational Fraction values, avoiding numerical tie ambiguity and
supporting deterministic comparison across supported Python runtimes.

With four available losses l1,l2,l3,l4, define signed recent learning
progress LP = ((l1+l2)-(l3+l4))/2. With fewer than four, LP = 0.
n(o,a) = sum(alpha)-3 is the confirmed visit count.
The action proposal maximizes the explicitly chosen candidate score

    score(o,a) = max(0, LP(o,a)) + 1/(1+n(o,a)).

The second term is a novelty/coverage component, not a measured improvement
or an external reward. Fixed canonical action order breaks ties. This is
a simple heuristic; no proof of convergence, complete coverage, calibrated
predictions, causal learning-effect superiority, or monotone progress is
claimed. Loss differences across small windows can reflect noise and
varying outcomes rather than learning. Coefficient 1, two-by-two windows,
uniform prior and observation-conditioned counts are development choices,
not approved experimental settings or replacements for frozen ECA-01 policy.

Example from a fixed synthetic arithmetic test, not an actual trajectory:
starting p = (1/3,1/3,1/3), before plain/action observe, supplied after marked.
Pre-update Brier = 2/3. One confirmed record gives counts (1,2,1), next
p = (1/4,1/2,1/4). Other eight cells are unchanged. LP is still zero because
there are insufficient prequential records. The test uses no fixture
transition, learner-environment interaction or seed.

## 3. Bounded learner-facing interface

learner.py depends only on dataclasses, fractions, hashlib, json, re and sys.
It has no F02, fixture, network or filesystem interface. Frozen model state
contains manifest digest, bound journal head, count (<=64), 9 cells with
positive integer counts and bounded loss windows. Its deterministic
fingerprint binds policy identity, scope, manifest, head, steps, all counts
and exact rational loss values.

Protocol: canonical ASCII JSON bytes, max 2048 bytes, exact key sets,
no arbitrary text commands, paths, hidden states, seeds, or callback.
No automatic action or learner execution. Every request binds
SYNTHETIC-DEVELOPMENT-ONLY, policy identity, manifest digest, prior journal
head, and previous model fingerprint.

| Request | Required extra fields | Response/effect |
|---|---|---|
| PROPOSE | before observation | deterministic proposal bytes incl. action, scores, progress, counts and chosen predictive distribution; state unchanged |
| COMMITTED-SYNTHETIC | ordinal, before, action, after, F02 intent_id and record_head | exact next state and diagnostic response with pre-update probabilities/loss, post-update probabilities, signed progress and new fingerprint |

Commit frame must match next ordinal, original action proposal, F02 hash
domain and exact content. Replays/out-of-order frames, unknown fields,
invalid symbols, malformed/oversized/noncanonical bytes and mismatched
bindings are rejected. Fingerprints are content bindings, not authentication.
A local caller can compute a structurally valid synthetic commit frame;
the pure worker cannot attest genuine journal persistence. Only the trusted
controller adapter verifies actual local evidence before using this frame.
This is a byte-level contract with an in-process development adapter, not
an OS process/IPC isolation qualification. No learner subprocess or actual
IPC transport is deployed. F01/R01's already tested fixed probe is not
silently repurposed as this learner's runtime.

## 4. F02 binding and trusted controller

F03 uses exact F02 session label prefix EXP-F02-SYNTHETIC-F03-V010- with
nonempty suffix subject to F02 manifest restrictions. Manifest identity
is F02's digest; F03 model fingerprint separately includes POLICY.
The textual version tag and fingerprint do not independently bind all
future code/runtime/configuration into an externally authorized manifest.
The prior F02 receipt class remains distinct from the old G01 symbolic
receipt type. No conversion by merely asserting db_confirmed/receipt_confirmed.
Both prior guards stay byte-identical; G02 must integrate actual F01 bounds
and symbolic guard constraints explicitly.

SyntheticController creates only a fresh private F02 journal via the
existing API. No resume, runner, fixture call, callback or loop.
1. Verify current local journal with expected current model head and count.
2. Propose from immutable state. Require exact deterministic response and
   no mutation. Prepare durable F02 intent, verify its full binding.
3. Accept individually supplied synthetic outcome. Call F02 confirm.
4. Recompute expected full intent and receipt from current model/head;
   verify exact returned F02 receipt AND read-only audit of actual local
   DB plus detached receipts at expected new head. A forged receipt alone
   cannot advance the model. No update if F02 HOLD, pending, mismatch,
   error or missing acknowledgment.
5. Apply pure bound commit frame only now. Reconstruct from the complete
   verified synthetic journal and require exact resulting state and update
   response equality before publishing the new in-memory model state.
6. On any BaseException, set controller HOLD and interrupt F02 writer.
   No automatic retry, no learning continuation or journal overwrite.

Offline replay requires a caller-supplied expected head. It reads only
quiescent audited F02 evidence from the controller side, verifies each
canonical detached receipt against the recomputed expected content and
policy choice, replays pure updates, and audits again to detect changes.
Returns a forensic state and deterministic diagnostics, never a writer or
authority to resume. Replay shares the same arithmetic implementation;
this establishes deterministic consistency, not an independent proof of
algorithm correctness. Model state is not separately persisted; it can be
reconstructed from verified evidence. A crash or error after journal
finalization but before live model publication can leave complete durable
data and an unchanged model; forensic replay is not automatic live recovery.

## 5. Synthetic tests and evidence

Local environment: Debian 13.7 x86_64; system CPython 3.13.5 with
SQLite 3.46.1 and separate container CPython 3.12.16 with SQLite 3.55.0.
No packages installed or fetched. No external network connections for the
implementation or tests. The original source packages are untouched.

| Check | Result |
|---|---|
| F03 3.13.5 | 32/32 PASS, no skips, no ResourceWarning |
| F03 3.12.16 | 32/32 PASS, no skips, no ResourceWarning |
| Cross-runtime exact four-record synthetic reconstruction | equal head and model fingerprint |
| Original EXP-G01 regression | 22/22 PASS |
| Original F01 regression (container 3.12.16 with ctypes) | 12/12 PASS |
| Original F01-R01 regression | 22/22 PASS |
| Original F02 regression (3.13.5 and 3.12.16) | 41/41 each PASS |
| Prior four package source inventories | all 16 original members byte-identical |
| Direct learner/controller CLI refusals | exit 2 each |
| Strict Dell target F03 reproduction | OPEN |

Test coverage: uniform priors; immutable deterministic proposal; exact
prequential Brier and count update; context locality and novelty; positive
and negative progress and insufficient window; cap and invalid state;
malformed/noncanonical/oversized/foreign/duplicate frames; extra/hidden
fields; hash, ordinal, scope and policy mismatch; missing/pending/forged
receipt; returned receipt type; injected F02 commit fault and lost final
return; tampering after commit; model/replay mismatch; off-policy journal;
wrong external anchor and joint rollback; no resume; bypass and response
injection denial; source pin and altered dependency refusal before code
execution; exact pure-module imports and absolute launch refusal.

Cross-runtime fixture: four predetermined before/after symbol pairs
(plain,marked), (textured,plain), (plain,textured), (marked,plain).
Session EXP-F02-SYNTHETIC-F03-V010-CROSS-RUNTIME. No fixture or environment
consulted. Both runtimes produced the exact same journal head and model hash:

- head f29da6a2ec402113cb020b85b239981a738c1aa715571d9dfb723d79dac67f17
- model 210d5079a1ad694ad7830060a507dc429f647da7f1a2ae19d345ded9afa6984e

These are synthetic content hashes, not experimental outcomes, seeds, or
evidence of learning in an environment. The two test runtime passes are
not two pilot executions.

## 6. Boundaries and integration work still required

- G02 must implement/qualify actual supervised learner process and bounded
  IPC, with F01 filesystem/network/process/runtime isolation verified for
  the new required standard-library components. F03 is NOT a deployed
  process boundary; Python module separation alone is not security.
- Controller is trusted single-owner. Host/filesystem races, concurrent
  writers and malicious administrator are outside scope. F02 local
  hashes/receipts still do not supply independent latest-head authority.
  Even an expected local head is not an independent attestation.
- Explicit manifest freeze for model/policy/source/runtime, seed-domain
  reservation/disjointness (if needed), declared run/observation checkpoints,
  actual time/RAM/output limits and independent watchdog/stop qualification
  remain open. No source binding can bypass the need for fresh authorization.
- F03 uses same visible symbols but no implementation of world transition,
  no authorized adapter, no learning loop and no exploration entrypoint.
  Integrated restart, durable model-update acknowledgment, cross-process
  message delivery and incident recovery are not qualified.
- The 64-record limit and bounded messages are development constraints,
  not a substitute for OS enforcement. Full-history replay at every
  confirmation is deliberately conservative, bounded but potentially costly;
  target resource qualification remains open.
- No claim about learning performance, scientific effect, real-world
  autonomy, or actual Baby-KI development from these synthetic tests.

## 7. Offline target reproduction

Requires the unchanged F02 package already extracted in the sibling
research/reference_models/exp01_g01_f02 directory. Do not copy a different
journal.py over it to make a source-pin failure disappear. Report mismatch.

    cd research/reference_models/exp01_g01_f03
    /usr/bin/python3 -B -W error::ResourceWarning -m unittest -v
    echo "$?"
    PY="$HOME/.local/opt/cpython-3.12.16/bin/python3.12"
    "$PY" -B -W error::ResourceWarning -m unittest -v
    echo "$?"
    /usr/bin/python3 -B controller.py
    echo "$?"
    "$PY" -B learner.py
    echo "$?"

Expected 32/32 and exit 0 on each runtime; direct CLI exit 2 each. Tests
use disposable private synthetic journals and no actual world transitions.
If any requirement fails, STOP and document. No network, package change,
baseline edit, permission weakening or run authorization.

## 8. Disposition

- EXP-G01-F01: fixed target development isolation probe qualified as reported.
- EXP-G01-F02: synthetic development/target regression passed as reported;
  earlier closure documentation/CLI evidence to be recorded separately.
- EXP-G01-F03: synthetic reference model/adapter prepared, tests PASS;
  strict Dell reproduction and actual protected transport qualification OPEN.
- EXP-G01 global completion not asserted; EXP-G02 OPEN.
- EXP-G03 NOT AUTHORIZED, EXP-G04/G05 BLOCKED.
- PRQ-05 Seed Freeze v2 unchanged, OC01–OC12 OPEN, PRQ-07 HOLD,
  PRQ-10 HOLD-NOT-AUTHORIZED.
- No exploratory learning, pilot execution, independent custody appointment,
  operational release, Git publication or pilot authorization.

## 9. Candidate source SHA-256 inventory

```text
6aa35757407d9306490fe896c3c0b6f4cbddddede0b33486a79da182e6549508  research/reference_models/exp01_g01_f03/controller.py
f22a4218720857819b98ece9c23b0a37eeeebcede0d3fe9211cb5d31a5a2fe99  research/reference_models/exp01_g01_f03/learner.py
4dee9359b91af9bf420552a8bd512aed57e4b5e31c725fed5b1cdc555fe8e0bc  research/reference_models/exp01_g01_f03/test_f03.py
```

Pinned F02 journal.py: `4cdf2bce418a0a8d0e5b1d92dfa6ea7802c4cde377583ab7c16299da7b92a60d` (not included in this additive package).
