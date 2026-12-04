# Security and dependency automation

- CodeQL analyses Python on every pull request into `develop` and `master`, on every push to them, and
  weekly on a schedule, so a new query reaches this repository without a commit (SCRUM-439). The check it
  produces is `Analyze (python)`, and branch protection requires it by that name beside
  `Rules and tests`.
- Secret scanning and push protection are repository settings, not files (SCRUM-439). GitHub enables both
  by default for a public repository, so nothing here turns them on and no workflow can; they are
  recorded here because a decision a reader cannot find is a decision nobody can review. If the
  repository ever goes private, enable both by hand and update this line.
- Dependabot opens weekly pull requests against `develop` for pip and for the actions pins (SCRUM-439).
  The pip ecosystem reads `requirements-dev.txt`, the compiled pin set and its `requirements-dev.in`
  source (SCRUM-440). There is no runtime manifest and there must not be an empty one, so the watch is
  scoped to the development pins rather than invented for a runtime dependency the package does not have.
- Routine minor and patch bumps are grouped per ecosystem, a major version gets its own pull request, and
  at most five are open at once: a queue nobody reads is the same as no queue. Dependabot commits carry a
  ticket key like every other commit here, and a pull request that is more than a bump gets retitled with
  the ticket it serves.
- The gates audit the pins, so a bot bump and an advisory are both caught: `pip-audit -r
  requirements-dev.txt` reads the same file Dependabot updates (SCRUM-440).
