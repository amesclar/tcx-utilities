"""The repository states its terms and its conventions, and they match the generated rules (SCRUM-437)."""

import importlib.metadata
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CONTRIBUTING = ROOT / "CONTRIBUTING.md"
LICENSE = ROOT / "LICENSE"
CODEOWNERS = ROOT / "CODEOWNERS"
PYPROJECT = ROOT / "pyproject.toml"
RULES = ROOT / "rules.json"


def params() -> dict:
    return json.loads(RULES.read_text(encoding="utf-8"))["params"]


def test_the_licence_file_is_mit():
    text = LICENSE.read_text(encoding="utf-8")
    assert text.startswith("MIT License"), "LICENSE is not the MIT text"
    assert "WITHOUT WARRANTY OF ANY KIND" in text


def test_pyproject_declares_the_licence_and_ships_the_file():
    """Read as text: `tomllib` is 3.11 and the package supports 3.10."""
    text = PYPROJECT.read_text(encoding="utf-8")
    assert 'license = "MIT"' in text
    assert 'license-files = ["LICENSE"]' in text
    assert "Programming Language :: Python :: 3" in text


def test_the_installed_metadata_states_the_licence():
    """The built metadata names MIT and ships LICENSE, so a download states its own terms."""
    try:
        metadata = importlib.metadata.metadata("tcx-utilities")
    except importlib.metadata.PackageNotFoundError:
        pytest.fail("tcx-utilities is not installed; run `pip install -e .` before the tests")
    assert metadata["License-Expression"] == "MIT"
    assert "LICENSE" in metadata.get_all("License-File")


def test_codeowners_covers_the_tree_and_the_vendored_rules():
    lines = [
        line.split()
        for line in CODEOWNERS.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    assert all(len(line) >= 2 for line in lines), "every CODEOWNERS line is a pattern and an owner"
    patterns = [line[0] for line in lines]
    assert "*" in patterns, "no catch-all owner"
    assert "/.rules/" in patterns, ".rules/ has no separate owner"


def test_contributing_names_the_conventions_the_rules_use():
    text = CONTRIBUTING.read_text(encoding="utf-8")
    settings = params()
    expected = [
        settings["project_key"],
        f"feature/{settings['project_key']}-123-<description>",
        f"{settings['project_key']}-123: <summary>",
        f"[{settings['project_key']}-123] <summary>",
        settings["trunk"],
        settings["release_branch"],
        settings["required_checks"],
        "AGENTS.md",
    ]
    missing = [item for item in expected if item not in text]
    assert missing == [], f"CONTRIBUTING.md does not state: {missing}"


def test_contributing_says_where_the_convention_starts():
    """The history before SCRUM-437 is named, so a reviewer is not left guessing which style is current."""
    text = CONTRIBUTING.read_text(encoding="utf-8")
    assert "scrum-NNN" in text, "the pre-convention history is not explained"
    assert "SCRUM-437" in text, "the note does not say where the convention starts"
