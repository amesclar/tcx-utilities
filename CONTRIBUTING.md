# Contributing

Short on purpose: the conventions below are this repository's choices, and the rules themselves are
generated. Read [AGENTS.md](AGENTS.md) for the full text rather than a copy of it here.

## A ticket first

Every change has a ticket in Jira with a story point estimate before a branch exists. The project key is
`SCRUM`.

## Branches

Create `feature/SCRUM-123-<description>` or `fix/SCRUM-123-<description>` from an up-to-date `develop`.
One pull request per change, into `develop`. `master` is the release branch and is only ever advanced
from `develop`, at a release.

## Commits and pull requests

- Commit subject: `SCRUM-123: <summary>`.
- Pull request title: `[SCRUM-123] <summary>`, and the body says what changed and why.

## The required check

`develop` and `master` require the `Rules and tests` check. It runs, in order:

```bash
python scripts/rules.py check            # the generated rule files match .rules/
ruff check . && ruff format --check .    # lint, security and formatting
pytest --cov                             # tests, with the coverage floor in .coveragerc
pip-audit -r requirements-dev.txt        # an advisory in a development tool fails the check
```

Run the same commands locally before you push; nothing merges on a red check, and no change makes a check
green by disabling it or lowering a threshold.

## Documentation moves with the code

The README is the front page, `docs/` holds the detail and its index lists every page, and every
capability lands in the requirements record with its ticket. `pytest tests/test_docs.py` enforces that.

## Before this convention

The history up to SCRUM-437 is pre-convention, not drift: those commits use a lowercase `scrum-NNN`
key instead of `SCRUM-NNN:` and were merged straight into `develop` without pull requests, because the
rules arrived with the repository rather than before it. Changes from SCRUM-437 on follow the sections
above.

## Licence

The code is MIT; see [LICENSE](LICENSE). By contributing you agree it is published under the same terms.
