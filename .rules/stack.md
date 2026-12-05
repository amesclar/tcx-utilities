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
