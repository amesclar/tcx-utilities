"""The package version has one source: VERSION at the repository root."""

from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import pytest

import tcx_utilities

VERSION_FILE = Path(__file__).resolve().parents[1] / "VERSION"


def read_version() -> str:
    """Return VERSION without its trailing newline."""
    return VERSION_FILE.read_text(encoding="utf-8").strip()


def test_version_file_is_the_only_source():
    assert VERSION_FILE.is_file(), "VERSION is missing from the repository root"
    assert read_version().count(".") == 2, f"VERSION is not a version: {read_version()!r}"


def test_package_matches_the_version_file():
    assert tcx_utilities.__version__ == read_version()


def test_installed_metadata_matches_the_version_file():
    try:
        installed = version("tcx-utilities")
    except PackageNotFoundError:
        pytest.fail("tcx-utilities is not installed; run `pip install -e .` before the tests")
    assert installed == read_version()
