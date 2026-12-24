# Research boundaries

- Keep runs offline, bounded and reproducible; do not introduce network access
  or real-world actuators without separate owner approval.
- Never supply hidden simulator state, transition tables or evaluation truth
  to a learner. Declare all priors, observations and action capabilities.
- Separate technical tests, exploratory findings and qualified research claims.
- Preserve historical experience; on persistence or replay failure stop.
- Use independent evaluation distributions for comparisons; retain all runs,
  report limitations, and avoid ranking policies on selected examples.
- Do not claim HSRT conformance or change external research baselines.
- Do not commit generated run databases, private research materials, secrets,
  or data from other repositories.
- Use Python 3.12 and run offline tests with
  `PYTHONPATH=src python -m unittest discover -s tests -v`.
