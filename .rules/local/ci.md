# CI

- The rules check is a step in the one job (`Rules and tests`), not a call to
  `amesclar/ai-rules/.github/workflows/rules-check.yml`. This repository has exactly one job, so a
  reusable workflow would add a second check name to require for the same commands, and the job already
  installs Python for the tests. wind-map makes the same choice inside its backend job.
- The job name is `Rules and tests`, which is what `rules.json` names as `required_checks`. Branch
  protection has to require that name verbatim on `develop` and `master`.
- The check reads `.rules/` as committed and clones nothing; only `sync` reaches the network.
