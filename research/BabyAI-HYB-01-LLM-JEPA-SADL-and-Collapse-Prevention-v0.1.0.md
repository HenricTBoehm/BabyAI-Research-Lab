# BabyAI — HYB-01: LLM–JEPA Integration, SADL and Collapse Prevention

**Version:** 0.1.0 · **Date:** 2026-12-25  
**Disposition:** PROSPECTIVE RESEARCH ADDENDUM — CONCEPT ONLY. No implementation, model choice, training, infrastructure decision or execution authorization. H0 and current EXP-G02 qualification remain the immediate priority.  
**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**

## 1. Scope and source identity

This addendum extends HYB-01 without modifying its previous documents. Source review at main commit `3435347ad47019d2562b0576783a1a87831e3011` (merge PR #20):

- [HYB-01 roadmap](BabyAI-HYB-01-Prospective-Hybrid-Cognitive-Architecture-v0.1.0.md), blob `0193f1fbe11f57554579b256a8602a219b9222eb`.
- [JEPA research note](BabyAI-HYB-01-JEPA-Prospective-Research-Note-v0.1.0.md), blob `b329cd8761a2a6921c1fae803d72343f844fc242`.
- [H2-J architecture](BabyAI-HYB-01-JEPA-Inspired-Learner-Architecture-v0.1.0.md), blob `ba089c8b1b47b2eb5e3a3b6f14fdca1747227486`.

The canonical technical reference remains SBC-01 at `f8d73886990f3ce3647ce07046fd5f5897f92c71`, tree `906b7d1364c4eed9a5bce6b21845c286f358d134`. The current nine-context statistical learner, ECA-01 study and Seed Freeze v2, SBC-02, and historical evidence are outside this change. This document neither closes nor creates an operational readiness gate. In particular it leaves K3-A, F03-D and integrated R02 qualification untouched.

## 2. Research hypothesis and allocation of responsibility

A combination of a learned predictive world model, a statistical reference and a language interface may improve generalization and eventual communication without replacing individual experience by pretrained linguistic knowledge. This is a hypothesis, not a result or a requirement to use an LLM.

| Component | Prospective role | Explicit boundary |
|---|---|---|
| External controller, guard, supervisor | Fixed, versioned authority over actions, isolation, budgets and transitions | No learned component can grant rights, enlarge budgets or release a session. |
| Persistent experience journal | Authoritative committed observation/action/outcome history | No neural or linguistic output is a verified experience by itself. |
| S: statistical learner | Adaptive Dirichlet model, observable Brier loss, local positive learning progress and novelty; independent numerical reference | Not an oracle for hidden world state; no capacity or safety judgment from confidence alone. |
| J: JEPA-inspired learner | Predict latent successor from permitted history and candidate action; observable probability readout | No access to hidden simulator state, future outcomes, pilot seeds or raw private journal. |
| L: optional LLM | Language interpretation, explanation, hypothesis or bounded candidate-goal proposals; later symbol grounding | Output is unverified proposal, not fact, action, reward, authorized experience or permission. No tools, network or unrestricted memory access. |
| External evaluator | Compare common observable forecasts, learning, retention, grounding, resources and failure evidence | No self-certification by S, J or L. |

Logical information flow (not a process or protocol specification):

    permitted observation/history -> S and J forecasts -> bounded proposal
                                      ^                   |
                                      |              external guard
                                      |                   |
                      verified commit/receipt <- actual environment outcome

    evidence-derived bounded summary <-> L (optional, later)
                                              |
                                      untrusted language proposal
                                              |
                                  external schema and authority check

Language output never traverses the commit gate as an environmental observation. A verbal hypothetical and an imagined JEPA rollout are explicitly tagged as such; they do not increase experience counts. The language channel does not bypass the guard or write to the journal. Both neural modules remain subject to independently enforced session limits and failure closure.

## 3. LLM integration without destroying developmental provenance

Three distinct research candidates, not an implementation sequence already authorized:

- **L0 — absent.** H0 and H1/H2-J evaluate learning from the agent's own committed experience. No linguistic prior. Preserve this indispensable control.
- **L1 — external linguistic observer.** A frozen, separately identified language model may later summarize only sanitized, permitted evidence in a non-actuating comparison. Its pretraining is explicitly external knowledge. The observer has no update influence on S or J and no contact with the environment. Compare explanations against the actual source record, including uncertainty/abstention, rather than treating fluent text as learned competence.
- **L2 — grounded language interface.** After a separately qualified language-capable environment, evaluate whether bounded language observations and actions can be associated with experience-derived concepts. A language proposal may be considered by a prospective selection rule only after independent verification and external authorization. Any pretrained LLM used here defines a distinct assisted arm; it must not be presented as an agent learning entirely from its own life history. A non-pretrained language-learning candidate is a different, longer-term research question, not assumed feasible with W0.

A possible protocol would bind model identity, input summary, permitted schema, confidence or abstention, proposal and its provenance to the experience prefix. Actual observations, supplied statements, deductions and hypotheses remain distinct evidence classes. No teacher signals, generated labels, rewards, semantic embeddings from pretrained L, or language-conditioned goals enter the experience-only arm. No specific LLM, tokenizer, parameter count, provider or installation has been chosen.

The original F03 learner validates the chosen action against its own policy. A later J/L-assisted action-selection arm would require the distinct action-independent statistical estimation interface already identified in HYB-01. No retrofit to the historical implementation or its exact replay oracle.

## 4. Representation collapse: an open research problem

For H2-J, low latent prediction error can coexist with poor predictive competence. In the extreme, if both online and target encoders map every input to one constant and the predictor reproduces it, the latent objective can be zero. EMA and stop-gradient alone do not rule this out. The existing observable prediction/readout terms provide partial anchors, not a theorem of non-collapse. They need not preserve distinctions within a public observation that are relevant to future actions or longer histories.

Distinguish at least:

- Total collapse: nearly indistinguishable encodings across meaningfully different public histories.
- Partial/dimensional collapse: only a low-dimensional portion carries distinctions, possibly losing relevant action or history information.
- Encoder/projector mismatch: a downstream representation can appear well conditioned while the earlier encoder fails to retain useful variation.
- Legitimate compression: low rank or invariance when the omitted variation is genuinely irrelevant to the permitted prediction task.
- Trivial predictive success: a marginal observation frequency predictor or constant latent output scores deceptively well on an imbalanced or uninformative sample.

### 4.1 Independent diagnostic proposal

On a prospectively specified, adequately diverse set of permitted histories and fixed model versions, report separately at each encoder/predictor/projector interface (when present):

- centered variance, total and relative variation energy, covariance spectrum and effective rank; define zero-variance handling explicitly (rank zero, not an undefined entropy treated as a pass);
- observable prequential Brier and calibration, compared to S, history-only and conventional neural predictors, with context coverage and uncertainty;
- history and action ablations, distinction of histories relevant to observable future distributions, and retention under changing exposure;
- magnitude/variance of shared components and signal transmission across any future projection layer.

A small sample bounds empirical covariance rank by sample size minus one. The eight-dimensional H2-J latent need not occupy all dimensions in W0; nonzero variance can also be meaningless noise. Neither high rank nor a good statistical baseline proves a useful neural representation. Compare fixed evaluation histories at frozen checkpoints; do not compare changing latent coordinate systems as though they were invariant. The evaluator's held-out set never selects updates or regularization parameters. The independent S-model is an observable anchor, not a mathematical certificate of neural non-collapse.

Scientific degradation and technical invalidity remain separate: a valid low-rank model can be a negative research result; invalid state, evidence or protocol must produce HOLD.

## 5. SADL — Supply And Demand Loss

Terminology correction: in the JEPA research context, SADL refers to **Supply And Demand Loss**, not a generic name for autonomous developmental learning. The primary reference is Sun et al., *SADL: On the Demand-Supply Geometry of Representation Collapse*, arXiv:2611.21596v2 (revision 17 December 2026), https://arxiv.org/abs/2611.21596v2.

The authors identify a failure mechanism in which a batch-normalized projection can remove a large common component of encoder features, leaving downstream regularization unable to correct the upstream loss of distinctions. Their proposed auxiliary penalty relates the diversity the downstream representation requires to that retained and transmitted by the encoder. It acts when the estimated upstream capacity is inadequate. The authors report reduced collapse in their specified control/image experiments; this evidence does not establish a general theorem or transfer to BabyAI's sample-by-sample online regime. See also their [research code](https://github.com/zju3dv/SADL); no code, weights or datasets are adopted here.

A schematic notation for discussing the paper (not a complete SADL specification or a BabyAI training rule): if q is a nonnegative, detached downstream demand estimate and k an upstream supply estimate, the proposed discrepancy has the form max(0, log(q+epsilon)-log(k+epsilon)) squared, with positive epsilon. The paper's estimators, geometry and assumptions are essential. Arbitrarily substituting latent rank or Brier improvement for q or k would define a different loss, not an implementation of SADL.

### 5.1 Transfer questions for H2-J

- H2-J uses bounded tanh encoders, predictor and categorical readout, with **no batch-normalized projector** and one SGD step per new committed observation. The specific projector mechanism in the paper is not established in this architecture.
- The paper's batch statistics and transmission estimates are not generally identifiable from one online sample. A bounded reservoir of diverse committed histories could support later research, but capacity, sampling, episode isolation, update accounting and minimum sample adequacy require explicit design. No silently imported batch assumptions.
- A downstream regularizer cannot establish task relevance merely by increasing diversity. Compare against observable performance and history sufficiency. Preserve legitimate invariance and avoid over-regularization on sparse data.
- Any SADL-inspired adaptation must distinguish evaluation histories from training replay, bind the exact version, epsilon, coefficient, sample selection and numerical behavior, and declare insufficient evidence rather than reporting non-collapse.
- No change to the minimal H2-J loss weights or proposed 779 trainable / 424 EMA parameter values. Any new regularizer or projection layer is a distinct prospective ablation with its own compute and resource profile.
- Compare detection, prevention during learning and recovery of a degraded representation as separate hypotheses. Recovery cannot rewrite or relabel historical experience, and no automatic restart or retry is implied.

### 5.2 Alternative and complementary hypotheses

VICReg (Bardes, Ponce and LeCun, arXiv:2105.04906v3, https://arxiv.org/abs/2105.04906v3; ICLR 2022) motivates variance and covariance regularization as a comparison candidate. Compare it with the existing observable anchors and a SADL-inspired direct encoder term only after defining compatible objectives and sufficient data. A structurally different architecture cannot be used as evidence for one isolated penalty without matching the relevant controls.

## 6. Prospective experiments and decision questions

Only after H0 succeeds and separate research authorization:

| Comparison | Research question |
|---|---|
| S vs history-only statistical vs S+N0 vs S+J | Does latent prediction add predictive benefit beyond extra history and ordinary shared parameters? Existing H2 comparisons retained. |
| S+J vs matched S+J with a variance/covariance term | Does added diversity control help observable prediction/retention, and at what replay and computation cost? |
| Matched projector-bearing J candidates, with/without a direct encoder constraint | Is the SADL mechanism relevant to a deliberately defined architecture? Keep architecture and demand regularizer identical within the paired comparison. |
| J with L0 vs a separately identified L1/L2 arm | Does language add measurable grounded communication or planning benefit beyond world-model learning? Keep external linguistic knowledge declared and avoid claiming equal information when pretraining differs. |

Use identical permitted chronological experience streams for initial predictor comparisons; later interactive alternatives require separate protocols and independently defined environments. Predeclare sample adequacy, multiple initializations, practically relevant effect margins, noninferiority/resource constraints, failure classification, and all attempts. Neither rank alone nor latent loss alone is a success criterion. No ECA-01 pilot seeds, no training on held-out evaluation outcomes, no unqualified hardware or numerical reproducibility assumption. No pretraining of the experience-only learner. All new learned-state changes remain commit-bound and checkpointed, with prior forecast captured before the outcome is known.

Open questions (research identifiers only, not readiness gates):

- Q1: When does a JEPA representation retain action-relevant distinctions lost by the nine-context estimator?
- Q2: Which collapse diagnostics discriminate harmful degeneracy from legitimate compression under sparse correlated experience?
- Q3: Can a SADL-like upstream/downstream capacity comparison be made statistically meaningful within bounded online replay, and does it improve common observable endpoints relative to matched alternatives?
- Q4: Can language become grounded in verified individual experience without importing undeclared epistemic authority?
- Q5: Does the combination justify its additional computation, memory, reproducibility and integration cost?

## 7. Roadmap relationship and disposition

H0 remains the present objective. H1/H2 investigate non-pretrained prediction and history, H2-J remains an optional comparative candidate; collapse work belongs to its prospective scientific validation, not current containment qualification. H3 concerns later hybrid selection; H4 may support richer observations and grounded language interfaces, while H5 retains externally authorized structural growth. LLM involvement is optional and is never a prerequisite for H0. The sequence expresses dependencies and possible research directions, not an operational commitment.

Conceptual review checked consistency with the existing F03 statistical reference, H2-J dataflow and absence of a projector, chronological updates, provenance, authority boundaries and the published SADL abstract/method overview. Empirical efficacy, full transfer of the paper's estimators, formal non-collapse guarantees and operational resource adequacy remain OPEN. No implementation, tests, training, source-baseline modifications, provisioning, K3-A activation, learner start, exploration, or pilot authorization.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
