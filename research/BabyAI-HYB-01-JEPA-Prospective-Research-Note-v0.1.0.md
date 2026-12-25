# BabyAI — HYB-01: JEPA as a Prospective Research Candidate

**Version:** 0.1.0 · **Date:** 2026-12-25  
**Disposition:** LITERATURE / CONCEPT ONLY — prospective candidate within HYB-01, not a new gate, approved implementation, infrastructure decision or execution grant.  
**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**

## 1. Binding and scope

This note supplements, without modifying, [HYB-01 v0.1.0](BabyAI-HYB-01-Prospective-Hybrid-Cognitive-Architecture-v0.1.0.md) (PR #19, original roadmap commit `9b5d4d4445f6368122d6ca00766e0db39b119c9e`, blob `0193f1fbe11f57554579b256a8602a219b9222eb`). The canonical SBC-01 source reference remains `f8d73886990f3ce3647ce07046fd5f5897f92c71`. The current priority is H0: qualify the statistical learner and its protected exploration environment. An architectural analogy to JEPA neither establishes learned competence nor closes any readiness gate.

JEPA (Joint Embedding Predictive Architecture) is a family of approaches to learning predictive representations rather than reconstructing all details of raw observations. LeCun's 2022 position paper proposes self-supervised hierarchical predictive world models and intrinsic objectives as elements of a modular cognitive architecture. I-JEPA learns to predict representations of masked image regions; V-JEPA extends the approach to video. V-JEPA 2 combines very large-scale passive video pretraining with action-conditioned post-training for robotic prediction and planning. These are relevant precedents, not a demonstration of the BabyAI research hypothesis.

V-JEPA 2 reports pretraining on over one million hours of internet video and V-JEPA 2-AC post-training using under 62 hours of unlabeled robot video [3]. BabyAI instead proposes a small, initially non-pretrained learner developing from verified individual experiences. No import of pretrained weights or external video training is proposed.

## 2. Illustrative action-conditioned latent predictor

Let x_t be the permitted observation, H_t a bounded history of public observations and actions, and a_t a permitted candidate action. A future, separately authorized module might use:

- Context representation: z_t = E_theta(x_t, H_t).
- Prediction: zhat_(t+1) = P_phi(z_t, a_t).
- Target representation: z_(t+1) = E_bar_theta(x_(t+1), H_(t+1)).
- Illustrative prediction loss: ||zhat_(t+1) - z_(t+1)||².

This is a schematic JEPA-inspired candidate, not an implementation or exact specification of I-JEPA, V-JEPA or V-JEPA 2. The target encoder may use the successor observation only after the outcome is observed. At prediction time, neither future observations, hidden simulator state, fixture tables nor evaluation truth may enter the learner. Training occurs only after the independently verified experience commit.

Additional design obligations include preventing representation collapse (constant or uninformative embeddings), preserving useful distinctions under partial observability, handling genuine stochasticity/multiple plausible outcomes, controlling encoder drift, and binding both encoders, predictor, optimizer, RNG and history to versioned checkpoints. Small or zero latent prediction error alone is not evidence of competence. The loss is not directly comparable to the current Brier loss; a common observable prediction head/evaluator and prospective calibration/retention criteria would be required.

## 3. Relationship to the hybrid architecture

| Component | Disposition |
|---|---|
| Statistical reference learner | Preserve original Dirichlet/Brier learner and policy as a separate reference. |
| Neural predictor | Initially a small non-pretrained shadow model; JEPA-inspired representation learning is a candidate, not a selected architecture. |
| Temporal history | Compare learned representations with a bounded non-neural history model before attributing benefit to JEPA. |
| Intrinsic motivation | Keep externally specified local learning-progress and novelty criteria; latent error or disagreement is not a permission or proof of progress. |
| Journal and checkpoints | Verified individual experience remains authoritative; learned latents and hypothetical rollouts are derived objects, never new observations. |
| Action and release controls | External controller, safety boundary, resource profile, custody and independent evaluation remain non-learned and separately qualified. |

The historical F03 model binds updates to its own deterministic action selection. A distinct future hybrid candidate would need to separate statistical estimation from action choice, while preserving the original reference code. No JEPA component may directly dispatch actions, self-authorize expanded capabilities, modify release rules, or use failure as a reason to bypass HOLD.

## 4. Prospective comparative research

After H0 qualification and separate authorization, use a fair baseline ladder:

1. S: existing statistical learner.
2. S + bounded non-neural history.
3. S + conventional small neural observation predictor, with comparable history.
4. S + JEPA-inspired latent predictor and common observable prediction head.

An offline prequential comparison on identical verified chronological data isolates predictive performance; later independently authorized interactive arms evaluate learning under each policy's actual trajectory. Use identical public observations/action capabilities, separately declared experience and compute budgets, disjoint seed namespaces, held-out contexts and independent evaluation distributions. No ECA-01 pilot seeds.

Assess common-outcome Brier loss/calibration, sample efficiency, generalization, retention, latent usefulness/non-collapse, runtime and memory, deterministic or prospectively bounded numerical replay, provenance, and failure/cleanup evidence. A gain in latent loss alone is insufficient; show practically relevant benefit over the non-neural history and ordinary neural baselines. Failure to establish benefit is a legitimate negative result.

In the current three-symbol W0 environment, the extra representation machinery may not justify its complexity. Six hidden locations and three public symbols motivate history-based prediction, but do not by themselves guarantee a JEPA advantage. A richer environment must itself be separately specified and qualified; no hidden location IDs are learner inputs.

## 5. Roadmap disposition

| HYB-01 stage | JEPA relevance |
|---|---|
| H0: statistical learner | No dependency on JEPA. Current qualification remains the priority. |
| H1: neural shadow model | Optional simple predictor first; no pretrained model requirement. |
| H2: temporal history / generalization | Candidate comparison of learned predictive embeddings. |
| H3: hybrid selection | Only after positive independent evidence and explicit approval. |
| H4: perception / abstraction | Candidate for richer structured sensor inputs. |
| H5: structural development | Hierarchical latent models as a research hypothesis, not a planned release. |

No new subproject or automatic transition is created. This note does not alter HYB-01, SBC-01, SBC-02, PRQ-05, the scientific pilot design, or current K3-A qualification work. No implementation, tests, network provisioning, learner execution, exploration or pilot release.

## 6. Primary references

1. Yann LeCun (2022), *A Path Towards Autonomous Machine Intelligence*, position paper v0.9.2: https://openreview.net/pdf?id=BZ5a1r-kVsf
2. Assran et al. (2023), *Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture*: https://arxiv.org/abs/2301.08243
3. Assran et al. (2025), *V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning*: https://arxiv.org/abs/2506.09985
4. Meta (2024), *V-JEPA: The next step toward Yann LeCun's vision of advanced machine intelligence*: https://ai.meta.com/blog/v-jepa-yann-lecun-ai-model-video-joint-embedding-predictive-architecture/

Owner-provided discussion link: https://www.youtube.com/watch?v=O3F5Vagiusc — video contents could not be retrieved; this note relies on the references above, not on unverified video claims. Neither biological validity nor originality is established here.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
