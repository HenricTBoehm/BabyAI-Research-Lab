# ECA-00 — Experience baseline

Date: 2026-12-24. Status: development candidate; exploratory technical baseline.

## Scope

Can a bounded online agent acquire a predictive observation-transition model
from its own interaction stream, starting without acquired transition counts?
The answer concerns this finite synthetic fixture only. Sensor alphabets,
symmetric pseudocounts, policies, and the simulator are designed priors.

## Development checks

* Cold start, normalized categorical updates and local updates.
* Bounded, deterministic simulated motor responses.
* Explicit random and least-visited exploration strategies.
* Pre-observation prediction and post-observation learning.
* Persisted experience and exact deterministic replay across a split run.
* Reject configuration mismatch, gaps, inconsistent replay, and smaller budgets.
* Inject a pre-write persistence failure and stop without continuing the run.

## Smoke runs (not a qualified comparative study)

Executed locally on CPython 3.12.16; seed 42, 1,000 interactions per run.
Unit pseudocount per possible observation. Window length 100, with natural-log
loss (lower is better). These are descriptive prequential results on the exposed
development world; the policies generate different trajectories.

| Policy | First 100 | Last 100 | Overall | Observed pairs |
|---|---:|---:|---:|---:|
| random | 2.281742 | 0.668114 | 1.094348 | 40 |
| least-visited | 2.477598 | 0.581969 | 1.118732 | 40 |

Both runs show falling window loss. The least-visited run has a lower final
window loss but a higher overall loss. Neither result proves superiority.
The tests deliberately include a known development fixture; this is not
independent validation. Report failed and incomplete attempts separately in a
future qualified experimental design.

## Open work (not authorized as a study)

1. Freeze a common, independent evaluation distribution and compare over
   multiple environment seeds, with fixed interaction budgets and full logging.
2. Test hidden-state aliasing, stochastic observations and rule changes;
   distinguish noisy observations from an inability to learn.
3. Add a learning-progress policy with a transparent estimator and exploration
   floor, then test against competent count-based and random baselines.
4. Only then specify regulation and governance variants with explicit local
   states, interfaces, transition semantics, safety and liveness criteria.
   Do not infer formal theory conformance from software structure.
5. Define developmental milestones through observable behavior, not labels
   implying self-awareness, intelligence, or consciousness.

The current replay checks detect mismatches for the deterministic fixture;
they cannot establish cryptographic integrity, prevent direct database edits,
or guarantee general crash recovery. Runtime and schema versions are bound to
the stored configuration. A version migration policy is not implemented.
