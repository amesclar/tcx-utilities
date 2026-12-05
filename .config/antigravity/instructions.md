<!-- GENERATED FILE. Do not edit by hand. -->
<!-- Source of truth: the .rules/ layers (core at https://github.com/amesclar/ai-rules v0.2.4, stack python-cli, then group and local).
     Change a rule there, then run: python scripts/rules.py render -->

# Project rules for AI coding tools

You must follow every rule below for every task, without waiting to be asked. Every agent tool this
repository supports reads the same generated body.

---
<!-- from .rules/core/01-git.md -->

<!-- rule: git -->
# Git, tickets and branches

Stack-blind: these hold whatever the language, the framework or the tracker. A repository fills the
placeholders from `rules.json`; it does not rewrite them.

- **A ticket first.** Every change — code, documentation, configuration and these rule files — has a
  ticket in Jira. If it has none, create one with a story point estimate before you create the branch.
- **"Create ticket to …" means plan, not do.** Create it with a thorough plan — scope, steps, decisions
  needed, tests, acceptance criteria and an estimate — and put the same plan in your reply. Creating the
  ticket, its links and its child tickets is allowed; questions about unclear scope go in the reply.
- **Then wait for direction.** Do not implement, branch or change files for that ticket until the user
  explicitly says to proceed (for example "implement SCRUM-123" or "go ahead").
- **Name the owning repository in the tracker's system field.** A ticket carries the repository its change
  lands in, in the field the tracker keeps for it (`System` in Jira), and the value is one the field
  already offers. Read the field's options before the write: if the owning repository has no option,
  stop, say which option is missing and which repository needs it, and leave the field unset. Do not
  invent the option, create it, substitute a near match or fall back to a retired one; a person adds the
  option in the tracker's field configuration first, and the value is set once it exists.
- **The value comes from the ticket, not from the checkout.** The repository is the one that owns the code
  the ticket changes; the repository the working copy happens to be is not evidence of it.
- **The ticket appears in the branch, the commit and the pull request.** The project key is
  `SCRUM`.
- **Branch naming:** `feature/SCRUM-123-<description>` or `fix/SCRUM-123-<description>`,
  created from an up-to-date `develop`.
- **Commit messages:** `SCRUM-123: <summary>` — the key, a colon, then what changed.
- **Pull request titles:** `[SCRUM-123] <summary>`.
- **Every change goes on a branch** and is merged through a pull request. Never commit directly to
  `develop` or `master`, not even for a one-line or rules-only change. If you notice uncommitted
  work on either branch, create the branch first and commit there.
- **Nothing is complete until the required checks pass.** Merge only when every check branch protection
  requires is green: Rules and tests. Do not use an administrator bypass; if a bypass seems necessary,
  ask.
- **Mark the ticket done when the checks pass,** before the merge. Skip a ticket that is already done,
  and do not mark one done when the pull request only partly delivers it — comment why instead. If a check
  fails afterwards or the pull request is closed unmerged, move the ticket back and say why.
- **Record the merge hash.** Right after the merge, comment on the ticket:
  `Merged PR #<n> into <target> as <short-hash>`, where the hash is the merge commit on the target branch,
  not the branch commit.
- **Delete the branch after its merge,** locally and on the remote, as part of completing the merge. Do
  not wait to be asked. Verify first that it is fully merged (`git merge-base --is-ancestor`, then
  `git branch -d`, never `-D`); if the check fails, report it and ask instead of forcing.
- **Stacked pull requests:** retarget the dependent pull request to `develop` before deleting the branch
  it was based on, or the merge closes it.
- **Never delete** `develop` or `master`.
- **Estimate every ticket** with Fibonacci story points (1, 2, 3, 5, 8, 13) when you create it, and
  estimate a ticket you pick up that has none. Line count is an anchor, not the definition: weigh
  complexity, uncertainty and work that is not code. Split anything above 8 points.
- **Give the estimate a rationale:** one line at the end of the description,
  `Estimate: <n> points. <why>.`
- **Create an epic when a ticket is split** into two or more tickets and no existing epic covers the
  work: unpointed, titled for the outcome, listing every child with its estimate, the scope boundary and
  what is out of scope. Set the parent on every resulting ticket, the spike included; a `Relates` link
  between the pieces does not replace it. A fitting epic wins — use it rather than making another, but do
  not force pieces into an unrelated epic to avoid creating one.
- **Dependencies are links, not prose.** When one ticket cannot start or finish before another, link them:
  `Blocks` when one must be done first (the blocker points at the blocked ticket, which then "is blocked
  by" it), `Relates` for loose or parallel connections. Hierarchy is the parent field, not a link.
- **Check the blockers first.** When you pick up a ticket, read its "is blocked by" links; if a blocker
  is not done, say so before starting and ask how to proceed.
- **Say what you unblocked.** When you finish a ticket, name the tickets it blocked in your summary.

---
<!-- from .rules/core/02-tests.md -->

<!-- rule: tests -->
# Tests and gates

The policy here is stack-blind. Which command runs is the stack profile's business: this file says
"your gates", the profile says which command they are, and a stack is named in one place only.

- **Tests ship with the change.** Create or update unit tests for every functional code change without
  waiting to be asked.
- **A task is complete only when the declared gates run and exit 0.** No gates, no completion: a
  repository whose gate commands are unknown is not finished, whatever the code looks like.
- **Run the same checks CI runs before you push.** The commands come from the stack profile
  (`.rules/stack.md`), not from memory.
- **Branch protection is the enforcement.** `develop` and `master` require the checks to pass;
  do not push through them and do not use an administrator bypass without asking.
- **Fix findings; do not hide them.** Never make a check pass by disabling it, lowering a coverage
  threshold or adding a blanket suppression. A suppression needs a one-line reason next to it, in the
  code or the config.
- **Coverage thresholds ratchet up.** Each coverage gate a profile declares in its `coverage-gates`
  line sits at that gate's measured baseline rounded down, so it fails on a drop instead of tolerating
  one. The threshold is that gate's own parameter in `rules.json` — `backend_coverage` for a declared
  backend gate, `frontend_coverage` for a declared frontend gate — and a copy sets only the gates it
  has: no frontend gate, no `frontend_coverage`, and no sentence here claiming one. Raise a threshold
  with the release in which the baseline rises above it; lower one only with a linked ticket that
  states why, and record the new numbers in that release's notes.
- **One source, generated files.** A value that appears in more than one file is generated from one
  source, and a test fails when a generated file drifts. Do not edit a generated file by hand; change the
  source and regenerate.
- **A how-to is a skill, a what is a rule.** A reusable workflow (a skill, a runbook) explains how to do
  something and stays tool-neutral; a rule says it must be done. Keep the two consistent, and never put
  the same command in both places with different flags.
- **A profile that names no gates cannot satisfy this rule,** and there is no profile that can excuse it.

---
<!-- from .rules/core/03-docs.md -->

<!-- rule: docs -->
# Documentation

- **Documentation moves with the code.** Update the documentation in the same change, before or alongside
  the code, never afterwards.
- **The requirements record is live.** A capability that arrives, changes or leaves gets its requirement
  written down in the project's requirements file, naming the ticket that did it. The section titles are
  fixed by the repository's documentation rule: a new capability joins the matching group rather than
  adding a group.
- **Never complete a change of scope or of a technical dependency without the documentation for it.**
- **The front page stays a front page.** The README says what the project is, shows it, maps its
  architecture and links to the detail; longer material lives in `docs/`, whose index lists every page,
  and every relative link and image path resolves. The repository's documentation rule names the pages
  and the size limit.

---
<!-- from .rules/core/04-review.md -->

<!-- rule: review -->
# Release review

What the periodic deep review is, when it runs and what it must leave behind. It is not a release gate:
CI gates the release, the review produces tickets.

- **Every release is reviewed automatically.** The gates already run the documented tests, the linters,
  the dependency audits and the image scan; the review adds no blocking step to that list.
- **The deep review runs on a cadence:** every minor release, and any patch that touches dependencies,
  authentication or the content security policy. A handful of times a year.
- **Never by version parity.** An even-numbered patch is not structurally different from an odd one, and
  gating on parity would skip exactly the releases that change dependencies.
- **Between releases,** dependency updates and a periodic audit pass cover drift; the deep review is
  about structure, not advisories.
- **Documentation:** the documentation tests are green, the front page is inside its size limit and names
  only files that exist, every documentation page is still true, and nothing points at a file, route or
  setting that has gone.
- **Dependencies:** every audit is clean or every finding has a ticket; the dependency queue has been read
  and anything stale was merged or closed with a reason.
- **Maintainability on five axes.** *Size* — every source file under about 400 lines (list the
  largest); *duplication* — a helper used twice is shared, not copied; *coupling* — a module's imports
  stay inside its layer, and a service does not reach into the web layer; *coverage and tests* — the gates
  are at or above the measured baseline and no test only asserts a mock; *churn* — the files changed most
  often since the last minor are the ones worth splitting next.
- **Security and configuration:** headers on every response, every exception still justified in a
  comment, rate limits on the proxied endpoints, no secret in the repository or in a client bundle, and
  the deployed service still reporting its configured keys.
- **Record the outcome in one line, in the release notes,** and open every ticket it names before the
  release is tagged:

  ```
  Review: YYYY-MM-DD — clean
  Review: YYYY-MM-DD — follow-ups SCRUM-123, SCRUM-124
  ```

  A clean review says so; it never leaves the line out.
- **Read the override list.** Once a quarter, read every override in `rules.json`; an override nobody can
  explain any more is a rule waiting to be written upstream or dropped.

---
<!-- from .rules/core/05-release.md -->

<!-- rule: release -->
# Releases and versions

- **One source for the version.** A `VERSION` file holds plain semver `MAJOR.MINOR.PATCH` with no `v`.
  Nothing else is the version.
- **Keep the manifests in sync with it** using the mechanism the stack profile names. A test fails when
  they disagree, and the version is never hardcoded in code or markup: the build reads the file.
- **Release notes for every release,** one file per version, covering features, fixes, performance and
  rules, committed with the version bump. A release whose notes are missing is not a release.
- **Tag from the release branch,** `v` plus the contents of `VERSION`, with the notes as the tag message.
- **Dependency updates ride the next release.** They merge into `develop` like any other change, and
  `develop` deploys nothing.
- **A security fix may go straight to production:** cherry-pick the bump onto a
  `fix/SCRUM-123-<description>` branch from `master`, open the pull request against
  `master`, and cut a patch release so the image tag and the health endpoint stay traceable.
- **Dependency updates are scheduled, grouped and reviewed:** a weekly bot opens pull requests against
  `develop`, routine minor and patch bumps grouped per ecosystem, a major version on its own. The queue is
  read at review time rather than left to age.
- **Deploys are deliberate.** Nothing deploys `develop` automatically; a release is the only routine way
  production changes. A deploy from anywhere else is asked for by name, and the repository's deployment
  rule says where that is allowed.

---
<!-- from .rules/stack.md (python-cli) -->

<!-- profile: python-cli -->
<!-- coverage-gates: backend -->
# Stack profile: Python command-line tool

Supplies the commands the stack-blind rules leave to "your gates", for a Python command-line tool
with no service and no container image. Two layouts are supported, and a copy is one of them.

- **Packaged**: one distribution declared by `pyproject.toml`, installed as a console script.
- **Single module**: one script at the repository root, run as `python3 <module>.py`, with
  `requirements.in` compiled to `requirements.txt` for the runtime and a dev requirements pair for
  the toolchain. There is no wheel and no console script to install.

## Gates

Both layouts run the same lint and test commands. Run `ruff check .` and then
`ruff format --check .` for lint, security and formatting; run `pytest --cov` for the tests, whose
threshold lives in `.coveragerc`.

The build gate is where they differ.

- Packaged: the wheel builds and installs, so the gate is a build followed by an install into a fresh
  virtual environment and one run of the installed command.
- Single module: there is no artifact to install, so the gate is the module run on a checked-in
  fixture pair, for example `python3 <module>.py --dir tests/data`.

When the tool has dependencies at all, add `pip-audit`: over the installed environment for the
packaged layout, or against the compiled dev pins for the single-module layout. Run every command
CI runs before you push.

The Python suite is this profile's backend gate; its threshold is `backend_coverage` in `rules.json`.

## Packaging

- **Packaged**: `pyproject.toml` is the single source of the package: metadata, the build backend, and
  a `[project.scripts]` entry for every command the tool installs.
- **Packaged**: a console script is declared in `[project.scripts]`, never as a loose file in
  `scripts/`; the module it names has a `main()` that returns an exit code.
- **Packaged**: `setuptools.build_meta` with `[tool.setuptools.packages.find]` keeps the import package
  and the distribution name apart, so a build ships exactly the package the tests import.
- **Single module**: the script stays at the root and takes its inputs as arguments. It needs no
  `pyproject.toml`, and adding one only to satisfy this profile is not a gate.
- **Single module**: `requirements.in` holds the direct runtime pins and `requirements.txt` is their
  compiled lockfile; `requirements-dev.in` and `requirements-dev.txt` do the same for `pytest`, `ruff`,
  `pip-tools` and `pytest-cov`. A hand edit to a compiled file is drift, and a test that recompiles the
  pair is how that stays true.
- Installing the built wheel into a fresh virtual environment and running the command is the packaged
  build gate: a tool with no image is proved by the artifact a user actually installs. The
  single-module gate is the module run on a fixture pair.

## Tests

- `pytest`, tests in `tests/`, mirroring the import package or the module under test.
- The coverage threshold lives in `.coveragerc` as `[report] fail_under`, so `pytest --cov` enforces it
  with no flag anyone can drop from a command line.
- Every console script gets a test that runs `main()` against a fixture input and asserts the exit code
  and the output, not only the library function behind it. A single-module tool gets the same test by
  calling its `main()`.
- Parsers and converters are tested with fixture files checked in beside the test, so a format change is
  a diff and not a hand-built string.

## Dependencies

- Standard library first: a tool that reads, formats or converts a file format carries no dependency for
  what the standard library already does, and one that arrives is justified in the pull request.
- **Packaged**: runtime dependencies are declared in `pyproject.toml` with a lower bound; `pytest`,
  `ruff` and the build tooling go under `[project.optional-dependencies]` or a dev requirements file,
  never into the runtime set.
- **Single module**: runtime dependencies are pinned in `requirements.in` and compiled into
  `requirements.txt`; the toolchain goes in `requirements-dev.in` and `requirements-dev.txt`, and the
  compiled runtime file must not carry a toolchain pin.
- For the packaged layout, installing the project in a clean environment is the check that the declared
  set is complete: a module imported but not declared fails there and nowhere else. For the
  single-module layout, a clean virtual environment with the runtime pins installed and one run on a
  fixture pair is the same check.

---
<!-- from .rules/local/ci.md -->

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

---
<!-- from .rules/local/dependencies.md -->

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

---
<!-- from .rules/local/documentation.md -->

# Documentation

- **Where a document lives:** the README is the front page and stays under 15 KB — what the package is,
  the two commands with a transcript each, install, development and the layout. The detail lives in
  `docs/`, and `docs/README.md` indexes it: add a page to that index rather than growing the README.
- **The pages this repository has:** `docs/README.md` (the index) and `docs/product-requirements.md`
  (the requirements record). A new page is a new row there, not a new section in the README.
- **The requirements record has fixed section titles.** Each capability is one section, the heading is its
  title on a single line, and the section states the requirement first and then `+` implementation notes,
  each naming the ticket that added it. The titles are `summary`, `tcx input`, `command line`,
  `heart rate summary`, `loop pacing`, `versioning`, `packaging`, `quality and security checks`,
  `testing and documentation`. A capability that arrives or changes joins the matching section; a new
  capability that needs its own section adds it to this list in the same change.
- **The documentation test is the gate:** `pytest tests/test_docs.py` checks that every page in `docs/` is
  linked from the index, that every `# ` heading in the requirements record is a declared title, that the
  README is under its size limit, and that every relative link in those pages resolves. Every feature
  ticket updates its requirements section in the same change (SCRUM-435).

---
<!-- from .rules/local/rules-toolchain.md -->

# Rules toolchain

- `scripts/rules.py` is vendored from wind-map verbatim and is never edited here. An upgrade is a pull
  request of its own: `python scripts/rules.py sync vX.Y.Z` after the upstream tag lands.
- The `.freebuff/rules.md` target uses the `rules` variant, not the `freebuff` one. The `freebuff` variant
  always appends the "Workflow inventory for Freebuff" heading, and its content comes from an `inventory`
  block this repository cannot fill: wind-map points its block at `.agents/skills` and `.kiro/hooks`, and
  this repository has neither. Rendering it would promise an inventory and then list nothing, so the
  target is generated without it. When one of those directories is adopted, switch the variant back and
  add the block in the same change.
- `stack` is `python-cli`, which `manifest.json` ships from v0.2.0 on: `.rules/stack.md` is that profile,
  synced and listed in `.rules/upstream.json` beside the core files, so `check` no longer warns about a
  hand-written one (SCRUM-434, SCRUM-441). A gate or a sentence that is wrong belongs upstream in
  `profiles/python-cli.md` and reaches this copy with the next `sync vX.Y.Z`, never as an edit here.

---
<!-- from .rules/local/security.md -->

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
