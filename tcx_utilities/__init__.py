"""Utilities for reading Garmin TCX files."""

from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

try:
    __version__ = version("tcx-utilities")
except PackageNotFoundError:  # a source checkout that was never installed
    __version__ = (Path(__file__).resolve().parents[1] / "VERSION").read_text(encoding="utf-8").strip()
