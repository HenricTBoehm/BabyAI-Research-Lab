# BabyAI Research Lab

**Development candidate 0.1.0 — ECA-00 / From Birth to Experience**

An offline laboratory for experience-driven learning. The initial prototype starts
with zero acquired transition counts, receives sensor observations, autonomously
chooses motor commands, and updates a probabilistic model from the resulting
experience. No LLM, pretrained weights, internet access, or external actuator.

## Quick start

Python 3.12; no third-party runtime dependencies. From the repository root:

```bash
PYTHONPATH=src python3.12 -m unittest discover -s tests -v
PYTHONPATH=src python3.12 -m babyai --db runs/child-42.sqlite --seed 42 --policy least-visited --steps 1000
```

Continue the same simulated individual with the same configuration by increasing
the **total** step budget (not an additional step count):

```bash
PYTHONPATH=src python3.12 -m babyai --db runs/child-42.sqlite --seed 42 --policy least-visited --steps 2000
```

For a separate random-exploration baseline, choose a new file:

```bash
PYTHONPATH=src python3.12 -m babyai --db runs/random-42.sqlite --seed 42 --policy random --steps 1000
```

The SQLite file is local and ignored by Git. The runner reconstructs the
deterministic simulator, exploration RNG, and learner from persisted events,
verifying each event against replay before continuing. A different configuration
or inconsistent replay stops the run. Single writer only; not a security or
tamper-resistance boundary. Do not edit the database while a run is active.

## What is learned?

The environment's transition law is not supplied to the agent. Its sensor
alphabet is explicitly given: position (five values), light and contact (binary).
Four motor commands are available. The agent starts from a symmetric categorical
prior over the 20 possible observation tuples and only updates the observed
(observation, action, next observation) counts. No task reward is given.
The least-visited policy explores relatively under-sampled actions at the
currently observed tuple; it is not a learning-progress objective.

The environment is an exposed development fixture, not a held-out test.
It has a deterministic switch that changes the light. The observation tuple is
sufficient for this simple transition law; the model has no learned latent state,
language, hierarchy, causal inference or abstraction. Predicting transitions is
not evidence of general intelligence.

## Architecture

- `contract.py`: declared sensor and motor alphabets.
- `environment.py`: bounded synthetic world.
- `agent.py`: probabilistic online world model and two exploration policies.
- `experience.py`: persistent event records.
- `experiment.py`: bounded orchestration, replay and prequential loss.
- `tests/`: engineering assertions, including recovery and tamper inconsistency.

The experiment controller owns the simulator; the agent receives observations and
does not receive an environment reference. This is a software interface choice,
not process isolation. Log loss is computed from the probability assigned to the
actual outcome **before** its observation, using natural logarithms. The first
and last nonoverlapping windows contain at most 100 experiences each. Their
state/action distributions can differ, so the descriptive losses cannot establish
a comparative advantage.

## Research boundaries

ECA-00 establishes only initial implementation feasibility. A possible future
research programme includes learning-progress exploration, partial observability,
nonstationary conditions, holarchic regulation and epistemic governance. Each
requires its own explicit design, baselines, independent tests and scope decision.
No HSRT conformance, empirical superiority, consciousness or open-ended
development is claimed. No code or private research data from other repositories
is incorporated.

See [development protocol and observed smoke results](research/ECA-00.md).
Existing MIT license applies.
