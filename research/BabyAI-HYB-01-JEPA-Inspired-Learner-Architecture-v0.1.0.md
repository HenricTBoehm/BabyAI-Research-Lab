# BabyAI — HYB-01: JEPA-Inspired Neural Learner Architecture

**Version:** 0.1.0 · **Date:** 2026-12-25  
**Disposition:** PROSPECTIVE ARCHITECTURE CANDIDATE — CONCEPT ONLY. No implementation, model training, experiment, infrastructure selection or execution authorization. H0 and current EXP-G02 qualification remain the priority.  
**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**

## 1. Scope and source identity

This is an additive specification inside HYB-01, not a new research stream or readiness gate. It refines the [HYB-01 roadmap](BabyAI-HYB-01-Prospective-Hybrid-Cognitive-Architecture-v0.1.0.md) (blob `0193f1fbe11f57554579b256a8602a219b9222eb`) and [JEPA research note](BabyAI-HYB-01-JEPA-Prospective-Research-Note-v0.1.0.md) (commit `5eeacf0daecb9d9676a961c8108da83117c4050f`, blob `b329cd8761a2a6921c1fae803d72343f844fc242`). Reference: canonical SBC-01 `f8d73886990f3ce3647ce07046fd5f5897f92c71`, [F03 learner](reference_models/exp01_g01_f03/learner.py), blob `f43fc4840983906ccf9e70ba73fa1da337aa31b3`. Preserve the original F03 policy, ECA-01 study and Seed Freeze v2, EXP sources, historical evidence and release rules.

**Research hypothesis:** a compact, non-pretrained, action-conditioned latent predictor with a short public history may improve sample efficiency, generalization and retention relative to equally informed non-neural and conventional neural predictors; only a prospective comparison can establish that benefit. It is inspired by JEPA, not a reproduction of I-JEPA or V-JEPA 2. No external weights, internet-scale training or requirement for a particular ML library. Proposed dimensions, optimizer and loss weights below are design candidates, not qualified or owner-approved operational values.

## 2. Minimal perception and temporal input

Retain the public W0 alphabets: observations `plain, marked, textured`; actions `observe, explore, switch`. Both have three nominal categories represented by fixed three-component one-hot codes (no implied order or distance).

At decision t, let H_t consist of current observation o_t and the last L=2 completed observation-action pairs (o_(t-2),a_(t-2)), (o_(t-1),a_(t-1)), oldest first, from the same authorized episode. Each historical slot is 3+3+1 components, the last component being a validity mask. For missing slots use all zeros and mask 0; real slots use mask 1. Current observation has three components; input x_t has dimension 2×7+3=17. The candidate action is separate. The successor x_(t+1) is obtained only by shifting the two historical slots and appending the actual committed successor observation. Episode boundaries reset history explicitly. No learned recurrent state in this minimum candidate.

No hidden location IDs, transition table, simulator/fixture source, future outcomes, private evaluation information, arbitrary user data or external sensory input. The six hidden W0 positions and three public symbols may motivate history-dependent prediction, but a two-pair history is not assumed to be a sufficient statistic. If additional memory proves necessary, qualify it as a different prospective candidate; do not silently grow the window.

## 3. Concrete small neural architecture (candidate H2-J)

| Module | Layers (dense, with biases) | Role | Parameter count |
|---|---|---|---:|
| Online context encoder E_theta | 17 → 16 → 8, tanh at both layers | Public history to bounded latent z_t | 424 |
| Action-conditioned predictor P_phi | (8+3) → 16 → 8, tanh at both layers | Predict successor latent for each permitted action | 328 |
| Shared observable readout D_psi | 8 → 3, softmax | Decode categorical probabilities | 27 |
| Target encoder E_bar_theta | Same 17 → 16 → 8 as online encoder | Slowly moving target, no gradient updates | 424 |

**779 gradient-trained parameters; 424 EMA-updated target parameters; 1,203 parameter values overall.** Arithmetic: 17×16+16+16×8+8=424; 11×16+16+16×8+8=328; 8×3+3=27. Float32 raw parameter storage would be 4,812 bytes (approximately 4.70 KiB), excluding gradients, activations, data, checkpoint metadata and runtime/framework overhead. This is not a resource qualification.

Dataflow:

    verified public history x_t
             |
        E_theta
             |
           z_t -------- candidate action (one-hot)
             |                       |
             +-------- P_phi <-------+
                          |
                       zhat_(t+1) --> D_psi --> p_N(next observation)
                          | 
        compare AFTER verified commit only
                          |
              E_bar_theta(x_(t+1))

The readout D_psi is also evaluated on z_t to encourage encoding of the known current public observation. The target encoder is initialized as an exact copy of the online encoder, then updated by EMA after an accepted optimizer step. It never predicts/exports a hidden simulator state. Initial parameters generated from an explicitly bound, non-pretrained initialization; proposed Glorot-uniform encoder/predictor weights with zero biases, zero readout weights and biases for exactly uniform initial categorical forecasts under the defined arithmetic. No dataset-derived initialization. Actual seed namespace, RNG algorithm, implementation, numeric backend and thread configuration require later approval; a seed alone does not ensure bitwise reproducibility.

The existing statistical learner remains a separate reference. In initial shadow mode it alone determines proposals. N computes predictions for all three candidate actions without mutation and receives only the actual externally verified executed action and outcome for learning. The historical F03 code checks that the committed action is its own deterministic proposal; therefore any later hybrid-selection candidate must separately qualify an action-independent statistical estimation interface. No retrofit to the historical F03 model.

## 4. Prospective learning rule

Use the pre-update parameters and public input to form, for the action actually selected:

- z_t = E_theta(x_t).
- zhat_(t+1) = P_phi(concat(z_t, onehot(a_t))).
- p_N = softmax of the readout logits at zhat_(t+1).
- p_obs = softmax of the same readout at z_t.

Before the action, the observable predictions and input/model/journal-head identity are fixed and bound to the proposed decision. After the outcome is committed and independently checked, construct x_(t+1) from that verified outcome, and target z* = stopgrad(E_bar_theta(x_(t+1))). No target data in the prediction request; no retroactively changed prequential prediction.

Define three candidate loss terms, with B(p,y)=sum_k(p_k-1[k=y])²:

- J_lat = ||zhat_(t+1)-z*||² / (4d), d=8; bounded to [0,1] by tanh outputs.
- J_pred = B(p_N,o_(t+1))/2; normalized Brier prediction loss.
- J_obs = B(p_obs,o_t)/2; explicit observable anchoring of the context representation.

Illustrative total training loss:

    J = 0.50 J_lat + 0.40 J_pred + 0.10 J_obs.

Nonnegative weights sum to one. Report the **unnormalized** Brier B(p_N,o_(t+1)) separately on the same [0,2] scale as the statistical learner. Training loss is not the common research endpoint; J_obs is an auxiliary representation objective, not evidence of future prediction. A known current observation is not a hidden label or external target.

Candidate update: one deterministic SGD step per verified experience for theta, phi and psi (proposed learning rate 0.01, gradient global norm cap 1, no momentum); then bar_theta_new = 0.99 bar_theta_old + 0.01 theta_new. Gradients never flow into the target encoder or through the EMA update. Validate shapes, finite values, norms and probability simplex according to independently specified numerical rules. The numeric values are initial hypotheses only; no stability/convergence claim. No automatic retries, training-loop multiplication, hyperparameter search on evaluation data, or experience generation by imagined rollouts. No replay buffer or cross-episode learning reset except as prospectively declared; a future bounded replay policy would need its own provenance and compute accounting.

## 5. Representation collapse and uncertainty

An EMA target and stop-gradient alone do not prove non-collapse. A constant encoder can make a latent-only error misleadingly small. The common observable forecasting objective and auxiliary readout anchor are intended to make loss of observable distinctions detectable; neither guarantees meaningful latent geometry or preservation of longer history.

For a later prospectively fixed evaluation set of public histories:

- Report per-coordinate variance and centered covariance eigenvalues/effective rank; evaluate collapse separately across different observable contexts and within repeated observations with different permitted histories. Use sufficiently many distinct evaluation histories; do not estimate variance from one online sample.
- Check current-symbol readout and successor Brier/calibration, and distinguish low latent error with poor forecast (degenerate or uninformative representation) from successful prediction.
- Compare action-conditioned forecasts and history ablations; do not demand artificial action sensitivity when true outcomes are action-invariant.
- Specify data adequacy, collapse alarms, rank/variance thresholds and tolerance before data access. Effective rank on tiny W0 inputs need not equal latent dimension. No thresholds are operationally selected here.
- Use frozen encoder versions/checkpoints for cross-time representation comparisons. A changing coordinate system can make the latent loss appear to improve without observable competence. Do not equate absolute latent loss or its reduction with the original Brier learning-progress score.
- Future stochastic worlds may require a richer distributional latent predictor to avoid averages of mutually exclusive outcomes. The observable readout already supplies an explicit categorical distribution, but a single latent forecast is not a full probabilistic latent dynamics model.

A later study may evaluate a batch variance/covariance regularizer on a bounded, previously verified history reservoir, only with adequate sample size and separately approved replay budget. It is **not part of this minimal architecture**. No assertion of collapse prevention or transfer is made until measured.

## 6. Intrinsic motivation and later hybrid combination

Initially lambda=0 for action selection: N is shadow-only. Preserve the existing S context-local loss history, positive learning progress and novelty term. For comparison, track N prequential Brier over the same nine contexts and the same four-loss window as S; retain sample counts and uncertainty, including negative progress as a diagnostic. In a partially observed world this context is an aggregate, not a latent-state certificate.

A later separately authorized hybrid policy might combine common observable distributions:

    p_H = (1-lambda) p_S + lambda p_N, 0 <= lambda <= 1.

Use predeclared lambda and tie-breaking initially, evaluate learning progress of the actual mixed observable forecasts on their own historical sequence. Contextual weighting or disagreement-based exploration is a different research phase, dependent on independent calibration and learning evidence, not an automatic update. Never combine raw latent loss directly with the original Brier score. No action authorization follows from predictor confidence, observed progress or a confident latent representation. The external action guard remains authoritative; faults in the evidence/model/resource boundary are HOLD, not a silent fallback to S-only.

## 7. Commit-bound model continuity

Conceptual transition, not an executable interface:

1. Validate externally permitted observation and model/experience prefix; obtain read-only S/N forecasts and S proposal; record pre-outcome predictions, version and selected action in bounded evidence.
2. External controller checks authorization and prepares intent; only it dispatches the permitted environmental action.
3. Independently validate the durable outcome commit and receipt, manifest, head, ordinal and actual action. Otherwise no learning update.
4. Calculate prequential observable losses, construct verified successor history and detached target representation, propose one complete versioned S/N update.
5. Verify protocol invariants and numeric bounds; publish a single bound checkpoint containing S state and N online/target/readout state and history. Bind tensor shapes/dtype/byte order, initialization and optimizer/RNG state (including explicit absence where applicable), software/runtime hashes and exact experience head. Do not publish a partial update if either model fails. Preserve actual prior experience commit, pending/failure evidence, and HOLD without retry/resume.
6. Independent replay/verification and external acceptance remain separate from any new execution decision. The controller owns persistent journal and storage; learner has no write access to journal, receipts or environment.

An exact hash verifies artifact identity, not learning correctness or hardware durability. Require exact canonical bindings and event order, defined reproducibility of fixed CPU numeric steps within the qualified runtime and prospectively assessed numeric tolerances across runtimes only when separately authorized. Compare replayed probabilities, loss and checkpoint state; test small independent reference arithmetic/gradient cases and malformed/stale/foreign or nonfinite frames in a future implementation qualification. Existing 2,048-byte synthetic protocol frames and rational oracle cannot simply be presumed adequate for new parameters/checkpoints. An implementation and bounded protocol must be separately reviewed. No real-platform or executable claims follow from the diagram.

## 8. Comparative design and decision criteria

After successful H0 and separate approval:

| Arm | Inputs and differences |
|---|---|
| S | Original tabular statistical reference, original policy. |
| S+H | Tabular/sparse conditional estimator using the same two public historical pairs and explicit masks (distinct candidate). |
| S+N0 | Conventional small neural predictor with the same H_t, E/P/D topology and observable objectives, no target/latent training term; match or report parameter, update and compute differences. |
| S+J | Same topology/history plus target EMA and latent objective, H2-J candidate above. |

S+H guards against attributing a benefit of extra information to neural learning; S+N0 guards against attributing a benefit of ordinary shared parameters to JEPA specifically. For a clean ablation, specify common initialization/compute protocol and comparable observable-objective normalization in advance; target-only memory/compute differences are real resource costs. Initially compare on the identical verified chronological stream under S's selection; all forecasts come before outcomes and all updates after verified commits. A reported advantage on that stream is not evidence that a different action policy explores better. Later interactive comparisons require separate study design/authorization.

Endpoints: common prequential Brier mean/learning curve with uncertainty, time/experience to prospectively defined competence, calibration, held-out contexts and retention after new experiences, coverage, non-collapse diagnostics and resource footprint (CPU, AS/RAM, task count, I/O, evidence, replay costs). Keep training/evaluation splits, independent evaluator, all attempts/aborts, prospective practically relevant improvement/noninferiority margins and defined budgets. No ECA-01 pilot seeds; no reuse of evaluation outcomes for hyperparameter choice. A minimal W0 result may be negative because tabular or history-only models suffice. A richer environment and future model growth require their own qualification.

The 4.70 KiB raw weight estimate only supports plausibility of a small CPU candidate; no library, installation, runtime allocation or hardware recommendation is selected. Training/replay cost and exact Linux isolation/enforcement remain open. No transfer of existing EXP or F03-D resource permissions.

## 9. Disposition and sources

H0 remains the current project priority. H1 conventional non-pretrained shadow prediction can be an intermediate comparison; H2-J is the named prospective architecture candidate for H2, not a new gate. H3 mixing and richer H4 sensory representations are conditional on results and separate owner decisions. No claim of biological equivalence, originality, general intelligence, latent-model advantage, HSRT/PADC conformance or operational readiness.

Research grounding: [LeCun 2022 position paper](https://openreview.net/pdf?id=BZ5a1r-kVsf), [I-JEPA (2023)](https://arxiv.org/abs/2301.08243), [V-JEPA 2 (2025)](https://arxiv.org/abs/2506.09985). The [Ultralytics JEPA glossary](https://www.ultralytics.com/de/glossary/joint-embedding-predictive-architecture-jepa) provides a secondary conceptual forward-pass illustration, not a training protocol or a qualified implementation. The candidate architecture, dimensions, loss and study comparison above are our own prospective design choices; neither the glossary nor the cited papers validate them.

**Review scope:** read-only source comparison, layer-parameter and loss-bound arithmetic, design consistency only. No code, tests, training, infrastructure alteration, repository baseline alteration, or execution. No RR, EXP or PRQ gate closed.  
**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
