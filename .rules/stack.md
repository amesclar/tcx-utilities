<!-- profile: python-cli -->
# Stack profile: Python library with command-line entry points

Supplies the commands the stack-blind rules leave to "your gates", for one Python package that ships
console scripts and has no service, no frontend and no container.

## Gates

```bash
ruff check . && ruff format --check .    # lint, security and formatting
pytest --cov                             # tests, threshold in pyproject.toml
pip-audit -r requirements-dev.txt        # toolchain audit, when the pins change
python scripts/rules.py check            # this copy's rules are current
```

`python -m build` proves the package ships; run it before a release rather than on every change, and
import the console-script entry points in a test so a renamed `main` fails the gate.

## Tests

- `pytest` over `tests/`, mirroring the package module by module.
- Every test builds its own TCX fixture as text in a temporary directory. No test reads `data/`, the
  author's own recordings, or the network.
- A malformed or truncated TCX is a test, not an assumption: the extractors raise, and the test names
  the error it expects.

## Dependencies

- This package has no runtime dependencies, so there is no runtime lockfile to audit.
  `requirements-dev.txt` pins the toolchain and `pip-audit` audits the pinned tree.
- Adding a runtime dependency means adding `requirements.txt` and auditing it in the same change.
