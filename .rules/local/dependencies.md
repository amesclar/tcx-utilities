# Dependencies and pins

- There is no `requirements.txt` and there must not be an empty one. The package has no runtime
  dependency, so a runtime manifest would either be blank — inviting a `pip install -r requirements.txt`
  that does nothing — or grow the first dependency without an audit (SCRUM-440). Adding one is a decision
  with an entry in the requirements record, not a file dropped at the root.
- `requirements-dev.in` names the development toolchain unpinned; `requirements-dev.txt` is the lock
  compiled from it, `==` on every line, with the command in its header (SCRUM-440). Recompile with the
  Python the CI job uses, which is 3.12, and commit both files in the same change.
- `tests/test_requirements.py` is the drift gate: a hand edit to the lock that disagrees with its source,
  a line without an `==` pin, or a runtime manifest appearing at the root fails it (SCRUM-440).
- `pip-audit -r requirements-dev.txt` is a step in `Rules and tests`, over the same file Dependabot
  updates, so an advisory in a development tool fails CI instead of ageing in a queue (SCRUM-440).
