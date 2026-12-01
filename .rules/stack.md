<!-- profile: python-cli -->
<!-- coverage-gates: backend -->
# Stack profile: Python command-line tool

Supplies the commands the stack-blind rules leave to "your gates", for a Python package installed as a
command-line tool: one distribution, a console script, and no service or container image.

## Gates

```bash
ruff check . && ruff format --check .   # lint, security and formatting
pytest --cov                            # tests, threshold in .coveragerc
python -m build && pip install dist/*.whl   # the wheel builds and installs
```

When the package has dependencies at all, add `pip-audit` over the installed environment. Run every
command CI runs before you push.

The Python suite is this profile's backend gate; its threshold is `backend_coverage` in `rules.json`.

## Packaging

- `pyproject.toml` is the single source of the package: metadata, the build backend, and a
  `[project.scripts]` entry for every command the tool installs.
- A console script is declared in `[project.scripts]`, never as a loose file in `scripts/`; the module it
  names has a `main()` that returns an exit code.
- `setuptools.build_meta` with `[tool.setuptools.packages.find]` keeps the import package and the
  distribution name apart, so `python -m build` ships exactly the package the tests import.
- Installing the built wheel into a fresh virtual environment and running the command is the build gate:
  a tool with no image is proved by the artifact a user actually installs.

## Tests

- `pytest`, tests in `tests/`, mirroring the import package.
- The coverage threshold lives in `.coveragerc` as `[report] fail_under`, so `pytest --cov` enforces it
  with no flag anyone can drop from a command line.
- Every console script gets a test that runs `main()` against a fixture input and asserts the exit code
  and the output, not only the library function behind it.
- Parsers and converters are tested with fixture files checked in beside the test, so a format change is
  a diff and not a hand-built string.

## Dependencies

- Standard library first: a tool that reads, formats or converts a file format carries no dependency for
  what the standard library already does, and one that arrives is justified in the pull request.
- Runtime dependencies are declared in `pyproject.toml` with a lower bound; `pytest`, `ruff` and the
  build tooling go under `[project.optional-dependencies]` or a dev requirements file, never into the
  runtime set.
- `python -m pip install .` in a clean environment is the check that the declared set is complete: a
  module imported but not declared fails there and nowhere else.
