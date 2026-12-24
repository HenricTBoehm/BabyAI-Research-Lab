# ECA-01 — Intrinsic motivation through learning progress

Date: 2026-12-24. Version: 0.1.0. Status: PROPOSED — preparation only.
No implementation, experiment execution, scientific qualification or release
is authorized by this document. ECA-00 remains the bound, unchanged baseline.

## 1. Research target

Can an online learner preferentially allocate bounded exploration to contexts
in which its predictive model improves, instead of merely seeking novelty or
large prediction errors? A smaller common-evaluation excess log loss at an
equal interaction budget is the target; lower trajectory-specific loss alone
does not establish this. Motivation is an algorithmic selection mechanism,
not a claim of consciousness, emotion or intrinsically chosen ultimate goals.

Prior art: Oudeyer, Kaplan & Hafner (2007), *Intrinsic Motivation Systems for
Autonomous Mental Development*, IEEE Transactions on Evolutionary Computation,
11(2), 265–286, https://doi.org/10.1109/TEVC.2006.890271. This is a deliberately
small discrete operationalization of learning-progress ideas, not a replication
or original general theory of curiosity.

## 2. Formal candidate

Maintain ECA-00's categorical model with symmetric unit pseudocounts over a
declared finite sensor alphabet O, initially no acquired transition counts.
A local context is c=(o,a), the observed tuple and the motor command. Let
n_c be the number of committed experiences at that context. At its j-th visit:

    ell_c,j = -log p_{j-1}(o_next | c)

Compute and bind the prediction before observing the outcome or updating
counts. Store the resulting scalar loss with the experience. Let m >= 2
be a fixed number of visits, proposed m=8 for development. For n_c >= 2m:

    old(c) = (1/m) sum_{j=n_c-2m+1}^{n_c-m} ell_c,j
    recent(c) = (1/m) sum_{j=n_c-m+1}^{n_c} ell_c,j
    delta(c) = old(c) - recent(c)
    LP(c) = max(0, delta(c))

The two windows are nonoverlapping and indexed by context visits, not global
clock time. When n_c < 2m, progress is UNKNOWN, not zero. The signed delta
and actual counts are recorded; clipping only governs action preference.
A negative delta is an observation of worsening recent prediction, not
evidence of an inability to learn forever. The method is an estimator of
observed predictive improvement; stochastic fluctuations, selection and
changing outcome mixtures can produce misleading positive differences.

Candidate ECA-01 policy at observed tuple o:

1. With probability epsilon=0.10, choose uniformly over all permitted actions.
2. Otherwise, if any action has fewer than 2m visits at o, select the least
   sampled of those actions, with uniformly random tie-breaking.
3. Otherwise, if max LP(o,a)>0, choose a maximizer, with random ties.
4. Otherwise, fall back to least-visited rather than treating zero progress as
   permanent closure.

Record how each action was selected (epsilon, warm-up, progress, fallback).
Only committed experience advances model and progress history.
No evaluation truth, future outcomes, environment reference or task reward
is passed to policy selection. Action selection has no access to the oracle
evaluation module, even when both run within one process.

A minimal data structure is a bounded deque of 2m losses per context plus
visit counts; deterministic replay reconstructs this and the learner RNG.
Full historical events remain in the journal. Do not equate window eviction
with deletion of acquired knowledge. For persistent random variation,
estimate uncertainty or use a smooth confidence gate only in a separately
specified extension; a two-window difference is not a statistical test.

## 3. Competent comparison arms

All arms receive the same environment interfaces, alphabets, categorical prior,
learner update, permitted actions, total steps and evaluation checkpoints.
Policy-specific trajectories and action opportunities are recorded, not forced
to be identical. Equalize exploration floors and warm-up for the three
nonrandom score-controlled arms; random is uniform throughout.

| Arm | Exploitation preference after warm-up |
|---|---|
| A random | uniform |
| B least-visited | minimum n_c; ECA-00 original anchor also retained as descriptive reference |
| C prediction-error | maximum recent(c), using the same m visits |
| D learning-progress | maximum LP(c); fallback as above |

Arm B under the shared epsilon floor is not byte-identical to ECA-00's
least-visited policy; clearly name it in manifests. Arm C is a conventional
surprise-seeking control. These are bounded baselines, not a comprehensive
comparison to all active-learning methods. Compare D against both B and C;
D versus A alone is insufficient to establish a benefit from progress.

## 4. Environment and negative control candidates

- E0: unchanged deterministic line-switch environment, exposed development
  fixture, used for regression and basic interpretability.
- E1: new synthetic environment with a learnable deterministic transition and
  an alternative genuinely stochastic observation channel of declared
  conditional entropy. Require a fully observed Markov state in E1 so the
  categorical learner is not confounded by hidden-state aliasing. Both
  alternatives must be accessible with comparable action cost, without
  privileged navigation hints, with explicitly listed feasible contexts.
  A two-channel local fixture can give equal access; do not assert that a
  distant noise source in a navigation task has equal opportunity.
- E1 contains a "noisy TV" control: large irreducible prediction error need
  not imply actual improvement. Record allocation to stochastic versus
  deterministic alternatives and observe whether progress estimates remain
  positive by chance. No claim that this policy eliminates attraction to noise.
- Nonstationary rules, partial observability, learned abstractions and
  holarchic regulation are out of scope (subsequent investigations).

For E1, bind transition kernels and feasible context set to a simulator
version; expose only sensors/actions to learner. Use separate RNG streams
for environment and policy, with recorded seed derivation. Same paired seed
does not imply identical trajectories. The exact E1 implementation, oracle,
and parity checks are open and must be fixed before running comparisons.

## 5. Evaluation, budget and decision rules

At frozen checkpoints b in {0, 100, 250, 500, 1000, 2000}, perform read-only
evaluation without training or informing the policy. Define a common fixed
distribution w over feasible (o,a) before execution, initially uniform on
the independently enumerated support, not weighted by actual policy visits.
For synthetic known kernel q(outcome|c), compute

    CE(b) = sum_c w(c) sum_s q(s|c) [-log p_b(s|c)]
    H_q   = sum_c w(c) H(q(.|c))
    Excess(b) = CE(b) - H_q

This is expected KL(q||p_b) over the declared evaluation contexts; evaluate
all contexts, including unvisited ones (prior predictive). No clipping or
dropped zero-probability q terms besides the convention 0 log 0 = 0.
Model smoothing gives positive p. A uniform w is a chosen scientific target,
not necessarily the deployment distribution. Oracle is evaluator-only and
fixed separately from learner input. Add held-out simulated observations only
if a separate evaluation protocol needs them.

Candidate primary endpoint: common-distribution Excess at b=2000;
secondary: earlier checkpoints, prespecified trapezoidal area of excess over
the interaction budget, coverage (visited feasible pairs / feasible pairs),
allocation conditional on available opportunities, prequential trajectory loss,
runtime, persistence burden, and policy reason proportions. Cold-start
checkpoints should yield equality given common model and alphabet.
Raw stochastic allocation alone is not failure: some exploration is required
to estimate an irreducible distribution. Report opportunity denominator.
Record per-seed outcomes and failed/incomplete runs without silently dropping
them. No null-to-zero conversion for missing data.

Proposed development pilot (not a confirmatory sample-size claim):
20 paired seeds, 4 arms, 2 fixtures, 2,000 interactions per run = 320,000
interactions, subject to owner approval and capacity. Freeze exact seed list,
budget, m, epsilon, simulator implementations and oracle/weight identities
before execution; do not tune hyperparameters on the evaluation runs.
Any tuning uses distinct development seeds and then a new protocol. Pilot
precision, practical margin and overhead inform a later qualified design.
No superiority claim based on a single seed, overlapping windows, or
a selected checkpoint. A separate confirmatory protocol needs prespecified
meaningful difference, harm/burden tolerance, replication target, statistical
method and independent held-out setting. A nonsignificant difference is not
equivalence.

Candidate qualitative decision: continue only if D displays a repeatable
benefit on the common target relative to B and C under comparable costs,
without inappropriate concentration on irreducible noise. If results are
mixed, indistinguishable, or harm coverage, retain OPEN or simplify/stop.
Pilot observations are descriptive; no automatic adoption or HSRT inference.

## 6. Python implementation preparation

Suggested isolated development branch after separate approval:
- `agent.py`: policy interface, bounded LossHistory, candidate ProgressPolicy;
  preserve ECA-00 examples with explicit version/strategy selection.
- `environment.py` or new module: E1 stochastic negative control isolated
  from learner interface.
- New evaluator module: read-only common-support oracle evaluation, no
  references exposed to agent.
- `experience.py`: new versioned journal fields for pre-update probability,
  loss, chosen policy reason, committed step/head; validate configuration,
  environment seed, learner seed, source revision and schema before resume.
- `experiment.py`: deterministic replay of committed experience, evaluation
  snapshots, manifest (configuration and source hashes), full assignments
  with terminal dispositions; no network or new external dependencies needed.
- CLI: explicit bounded development mode; preserve ECA-00 commands and
  historical journals (no automatic migration); no actual study runner before
  approval and qualification.

Persistence prerequisite: see ECA-00 verification on valid-prefix truncation.
Add transaction-bound expected head/count and qualified externally retained
receipts before claiming complete comparative data custody. Reject unknown
mutations/mismatched receipts on reopen. A DB-local chain/checkpoint is not
tamper-proof. Preserve prior run identity, terminal states and historical
records. Failure after durable commit but before acknowledgement is distinct
from failure before commit; explicitly reconcile rather than blindly retry.

## 7. Engineering qualification matrix (required before pilot)

| ID | Fixture / property | Expected result |
|---|---|---|
| T01 | Birth, no visits | uniform prior, progress UNKNOWN, warm-up explores |
| T02 | Hand-computed loss series (m=2) | old=(4+2)/2, recent=(2+0)/2, delta=2, LP=2 |
| T03 | Constant and rising series | zero progress preference; signed negative retained |
| T04 | Nonoverlapping visit windows | unrelated context doesn't alter history |
| T05 | Distinct surprise vs progress rankings | high stable error loses to declining error in D after warm-up; C differs |
| T06 | Missing data, m/epsilon bounds, finite probability | explicit refusal or UNKNOWN; no fabricated value |
| T07 | Tie, warm-up and epsilon floor | seeded reproducibility, all actions permitted and reachable when context accessed |
| T08 | Pre-update ordering | loss measured using model before update; commit before learn |
| T09 | Replay and split-run identity | exact events and model/score state, RNG/reason trace |
| T10 | Persistence failure, gap, altered tail | halt, reconcile expected head/receipt without silent continuation |
| T11 | E1 context parity/entropy oracle | exact independent known kernels, no oracle supplied to learner |
| T12 | Common evaluation | same predictions score identically for all arms; evaluation never mutates model/RNG |
| T13 | Missing/failed runs | full assignment ledger; separate terminal disposition |
| T14 | ECA-00 regression | 15 existing assertions and reference smoke reproduction remain valid |

T02 uses nonnegative example losses as arithmetic fixture; zero loss need not
be attained by the smoothed categorical model. Tests are technical correctness,
not empirical support. A statistically noisy E1 run must not become a brittle
unit test promising improvement in every trial.

## 8. Gate for next step

GO for documentary preparation only. Before implementation and development
pilot, separately confirm scope, E1 parity and evaluation oracle, policy
details, custody design and resource budget. Before scientific interpretation,
freeze comparison protocol and independent use of results. No claim of
HSRT conformance; external theories and roadmaps are unchanged.
