# summary

Two command-line utilities over the `.tcx` files a Garmin watch records, released as one standard-library
package: `heart-rate-extractor` reports the maximum and average heart rate of an activity, and
`timing-loop-pacing` reports when a recorded loop reached each of its waypoints (SCRUM-436).

+ `pyproject.toml` declares both console scripts, `tcx_utilities/` holds the modules and the two
  root-level wrapper modules of the same names run the same `main` from a checkout (SCRUM-429).

# tcx input

An activity file is XML in the Garmin Training Center Database namespace: an `<Id>` giving the activity
start, and trackpoints carrying a `<Time>` and, depending on the device, a `<HeartRateBpm>` value and a
`<Position>` with latitude and longitude. Timestamps arrive as ISO-8601, with or without a `Z`, with an
offset, or naive; naive stamps are read as UTC (SCRUM-431).

+ `tcx_utilities/shared.py` parses it into a frozen `TcxActivity` of frozen `Trackpoint`s, so a caller
  cannot edit what the file said (SCRUM-431).
+ A trackpoint without a time is skipped, and a value that will not parse (a heart rate of `fast`, a
  latitude of `north`, an unreadable `<Id>`) is dropped rather than raised: the rest of the activity is
  still usable (SCRUM-431).
+ Files arrive as `--data-file PATH [PATH ...]`, or as every `*.tcx` in `--data-dir` sorted by name,
  case-insensitively; a missing file, a missing directory or an empty directory is an error naming what
  was looked for (SCRUM-431).

# command line

Both commands take `--data-file`, `--data-dir` (default `data`) and `--start-time ISO8601`, which ignores
the samples before an instant; by default an activity starts at its own first sample. They exit `0` when
every file was processed and `1` when the file or the directory named does not exist, printing the reason
instead of raising (SCRUM-432).

+ The two root-level wrappers (`heart_rate_extractor.py`, `timing_loop_pacing.py`) stay: they are how the
  tools run from a checkout that was never installed, and a test runs each one the way a script runs it,
  so a renamed `main` fails the gate. The README says so, and the console scripts stay the installed
  path (SCRUM-436).

# heart rate summary

Per file, the maximum heart rate with the time it happened and the average over the samples counted. A
file with no heart-rate samples still appears, saying so, rather than disappearing from the output
(SCRUM-429).

+ `summarize_heart_rate` filters to the samples at or after the start time and returns the maximum, the
  first timestamp holding it, the mean, and a sort time that falls back from the maximum's time to the
  activity's `<Id>` to the first position (SCRUM-431).
+ Files are printed in the order of that sort time, so a `--data-dir` run reads chronologically whatever
  the filenames say (SCRUM-431).

# loop pacing

Seven waypoints of one loop course — start, trail start, lower most, turn around, trail end, turn around,
end — matched to the trackpoints nearest each of them, with elapsed time since the start and the distance
in feet between the waypoint and the trackpoint that matched it. The match is an estimate and the output
says so: it reports where the track passed closest to a waypoint, not a split a watch recorded
(SCRUM-432).

+ A track with fewer than twenty points is matched whole; a longer one is split at the point nearest the
  turn-around waypoint, so the outbound and inbound halves cannot both pick the same trackpoint
  (SCRUM-431).
+ Elapsed time clamps at zero: a start time after the track prints `0:00:00` rather than a negative
  duration (SCRUM-431).

# versioning

`VERSION` at the repository root is the only place the version is written. `pyproject.toml` reads it as a
dynamic version and `tcx_utilities.__version__` reports the installed metadata, falling back to the file
in a checkout that was never installed (SCRUM-429).

+ `tests/test_version.py` fails when `VERSION`, the installed metadata and `__version__` disagree, and
  fails rather than skipping when the package is not installed (SCRUM-429).
+ Releases are tagged `v` plus the contents of `VERSION` from `master`, with the notes in
  `release-notes/` (SCRUM-436).

# packaging

The package is standard library only, so Python 3.10 or newer is the whole requirement and installing it
adds no dependency. `pip install -e .` is enough to put both console scripts on the path (SCRUM-429).

+ `requires-python = ">=3.10"` in `pyproject.toml` is the floor the toolchain is regenerated against
  (SCRUM-429).
+ There is no runtime lockfile because there is no runtime dependency; `requirements-dev.txt` is the pin
  set that `pip-audit` audits (SCRUM-431).
+ The development toolchain is pinned through one source: `requirements-dev.in` names the tools and
  `requirements-dev.txt` is the `==` lock compiled from it with pip-compile, recompiled rather than hand
  edited, and `tests/test_requirements.py` fails when the two disagree or a line loses its pin
  (SCRUM-440).
+ There is deliberately no `requirements.txt`: an empty runtime manifest would invite an install command
  that does nothing and an ecosystem watcher that can never act, so the decision is written in
  `.rules/local/dependencies.md` instead (SCRUM-440).
+ The source is MIT: `LICENSE` at the root, and `pyproject.toml` declares `license = "MIT"` with
  `license-files`, so the repository page and the built metadata both state the terms (SCRUM-437).
+ `CODEOWNERS` names the reviewer for the whole tree and, separately, for the vendored `.rules/`, so that
  policy cannot be changed without its reviewer (SCRUM-437).
+ `CONTRIBUTING.md` states this repository's conventions — the ticket, the branch, the commit subject, the
  pull request title and the required check — and links `AGENTS.md` instead of restating the rules
  (SCRUM-437).

# quality and security checks

`ruff check`, `ruff format --check`, the tests with the coverage floor in `.coveragerc`, and
`python scripts/rules.py check` run in one CI job named `Rules and tests`, on pull requests into
`develop` and on pushes to `develop` and `master` (SCRUM-430).

+ Lint is the shared rule set from `ruff.toml`: `E`, `W`, `F`, `I`, `B`, `S`, `C4`, `SIM`, `UP`, at 120
  columns against `py310` (SCRUM-428).
+ One suppression exists: `ET.parse` carries `# noqa: S314` with its reason, because the files come from
  the caller's own disk and ElementTree resolves no external entity; adding `defusedxml` would be the
  package's first runtime dependency (SCRUM-428).
+ CodeQL analyses Python on every pull request into `develop` and `master`, on every push to them and
  weekly, uploading to code scanning as the `Analyze (python)` check; secret scanning and push protection
  are repository settings, which no file here can turn on (SCRUM-439).
+ Dependabot proposes the pip and the actions updates weekly against `develop`, grouped per ecosystem with
  a major version on its own pull request and at most five open (SCRUM-439).
+ `pip-audit -r requirements-dev.txt` is a step in `Rules and tests`, reading the same file Dependabot
  updates, so an advisory in a development tool fails CI instead of ageing in a queue (SCRUM-440).

# testing and documentation

`pytest --cov` runs the suite and enforces the coverage floor; the tests build their own TCX fixtures in a
temporary directory and touch no network and no `data/` directory (SCRUM-431).

+ At 0.1.0 the suite is 60 tests over the three modules, both wrappers and the docs at 97% branch coverage against
  the 80 floor (SCRUM-436).
+ The floor is 97 from SCRUM-487: the suite measures 97.22%, so a gate at 80 tolerated seventeen points of
  regression, and the rules require it to sit at the measured baseline rounded down.
+ The rules are generated from `.rules/` by `scripts/rules.py`; `AGENTS.md` is the rendered copy and the
  rules are not restated in `docs/` (SCRUM-427).
+ This section and the index are checked by `pytest tests/test_docs.py`, which also fails on a relative
  link that does not resolve (SCRUM-435).
