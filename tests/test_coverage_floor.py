"""The coverage floor is one number in two files, so a change to one of them fails here (SCRUM-487).

`.coveragerc` is what `pytest --cov` enforces and `rules.json` is what the rules name; a copy may raise
the parameter but never lower it, and a floor that disagrees with itself is how a gate quietly stops
mattering.
"""

import configparser
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COVERAGERC = ROOT / ".coveragerc"
RULES = ROOT / "rules.json"


def floor() -> int:
    parser = configparser.ConfigParser()
    parser.read(COVERAGERC, encoding="utf-8")
    return parser.getint("report", "fail_under")


def parameter() -> int:
    return json.loads(RULES.read_text(encoding="utf-8"))["params"]["backend_coverage"]


def test_the_enforced_floor_is_the_declared_parameter():
    assert floor() == parameter(), f".coveragerc enforces {floor()} while rules.json declares {parameter()}"


def test_the_floor_is_above_the_floor_upstream_allows():
    manifest = json.loads((ROOT / ".rules" / "upstream.json").read_text(encoding="utf-8"))
    minimum = manifest["params"]["backend_coverage"]["min"]
    assert floor() >= minimum, f"the floor is {floor()}; the upstream minimum is {minimum}"


def test_the_floor_is_at_least_the_measured_baseline_rounded_down():
    """The rules say the gate sits at the baseline, so a number well under 97 is suspicious by inspection."""
    assert floor() >= 97, f"the floor is {floor()}, below the 97.22% the suite measures"
