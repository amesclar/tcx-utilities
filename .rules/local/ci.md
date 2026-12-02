# CI

- The rules check is a step in the one job (`Rules and tests`), not a call to
  `amesclar/ai-rules/.github/workflows/rules-check.yml`. This repository has exactly one job, so a
  reusable workflow would add a second check name to require for the same commands, and the job already
  installs Python for the tests. wind-map makes the same choice inside its backend job.
- The job name is `Rules and tests`, which is what `rules.json` names as `required_checks`. Branch
  protection has to require that name verbatim on `develop` and `master`.
- The check reads `.rules/` as committed and clones nothing; only `sync` reaches the network.
- `Rules upstream drift` (SCRUM-484) is scheduled weekly and takes a manual dispatch, and neither has
  ever run: GitHub reads `schedule` and `workflow_dispatch` only from the default branch, which is
  `master`, while the workflow landed on `develop`, so the Monday cron has never fired and a dispatch
  is a 404 until a release carries the file across (SCRUM-488, SCRUM-494). Since SCRUM-486 it compares
  content rather than versions: it digests the core files, the profile, the generator floor and the
  parameter schema against the newest `vX.Y.Z` tag ai-rules has cut, so a tag that changed only the
  release tooling leaves no issue — v0.2.1 changed no rule text and still cost a re-pin pull request
  whose only content was the version stamp. It leaves one issue rather than failing a build, because
  a scheduled red mark is one nobody reads, and it closes that issue itself on the first run that
  finds the copy level. It reports the gap and never closes it: a sync is a rule
  change and arrives as a pull request like any other.
