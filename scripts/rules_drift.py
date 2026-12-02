"""Compare the vendored rules with a newer upstream tag, by content (SCRUM-486).

The drift check compared the `version` in `.rules/upstream.json` with the newest tag ai-rules had cut
(SCRUM-484), so a release that changed only release tooling read exactly like a change to the rules:
v0.2.1 cost this repository a seven-file pull request whose only content was the version stamp in each
generated header (SCRUM-485).

This script answers the question a version cannot: is the content the same? It digests a manifest — the
core list, the profile, every file's sha256, the generator floor, the overridable list and the parameter
schema — for the pinned copy and for an upstream tree, and compares the two.

Usage:
    python scripts/rules_drift.py --pinned .rules/upstream.json
    python scripts/rules_drift.py --pinned .rules/upstream.json --source DIR [--github-output FILE]

The status is `level` when the versions agree, `same-content` when a newer tag ships the same rules and
parameters, and `different` when any of them changed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

CORE_PREFIX = ".rules/core/"
STACK_PATH = ".rules/stack.md"
MANIFEST_KEYS = ("core", "generator", "overridable", "params")


class DriftError(Exception):
    """A manifest or a tree that cannot be compared."""


def _sha256(path: Path) -> str:
    """Return the hex sha256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_json(path: Path) -> dict:
    """Return the JSON object at `path`, or raise a DriftError naming it."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise DriftError(f"{path} does not exist") from error
    except json.JSONDecodeError as error:
        raise DriftError(f"{path} is not valid JSON: {error}") from error


def _digest(manifest: dict, files: dict[str, str]) -> str:
    """Digest everything a copy renders from, so two copies with equal digests are the same rules."""
    payload = {
        "core": list(manifest.get("core", [])),
        "generator": str(manifest.get("generator", "")),
        "files": dict(sorted(files.items())),
        "overridable": sorted(manifest.get("overridable", [])),
        "params": manifest.get("params", {}),
        "profile": manifest.get("profile"),
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def pinned_digest(manifest: dict) -> tuple[str, dict[str, str]]:
    """Return the digest of the pinned copy and its file hashes under manifest-relative names."""
    files = manifest.get("files", {})
    normalized: dict[str, str] = {}
    for name in manifest.get("core", []):
        try:
            normalized[f"core/{name}"] = files[f"{CORE_PREFIX}{name}"]
        except KeyError as error:
            raise DriftError(f"the pinned manifest does not hash {CORE_PREFIX}{name}") from error
    profile = manifest.get("profile")
    if profile:
        try:
            normalized[profile] = files[STACK_PATH]
        except KeyError as error:
            raise DriftError(f"the pinned manifest does not hash {STACK_PATH}") from error
    return _digest(manifest, normalized), normalized


def upstream_digest(root: Path, profile: str | None) -> tuple[str, dict[str, str]]:
    """Return the digest of the upstream tree at `root` and its file hashes under the same names."""
    manifest = _read_json(root / "manifest.json")
    normalized: dict[str, str] = {}
    for name in manifest.get("core", []):
        path = root / "core" / name
        if not path.is_file():
            raise DriftError(f"the upstream manifest lists a missing file: core/{name}")
        normalized[f"core/{name}"] = _sha256(path)
    if profile:
        path = root / profile
        if not path.is_file():
            raise DriftError(f"the upstream tree does not ship {profile}")
        normalized[profile] = _sha256(path)
    return _digest({**manifest, "profile": profile}, normalized), normalized


def compare(pinned: dict, upstream_root: Path) -> dict[str, object]:
    """Return the pinned version, the upstream version, the status and what changed."""
    pinned_hash, pinned_files = pinned_digest(pinned)
    profile = pinned.get("profile")
    upstream_hash, upstream_files = upstream_digest(upstream_root, profile)
    pinned_version = str(pinned.get("version", ""))
    upstream_version = str(_read_json(upstream_root / "manifest.json").get("version", ""))
    changed = sorted(
        name for name in set(pinned_files) | set(upstream_files) if pinned_files.get(name) != upstream_files.get(name)
    )
    if not changed and pinned_hash != upstream_hash:
        # The files are identical, so what moved is the generator floor, a parameter or the file list.
        changed = ["manifest"]
    if pinned_version == upstream_version:
        state = "level"
    elif pinned_hash == upstream_hash:
        state = "same-content"
    else:
        state = "different"
    return {
        "pinned": pinned_version,
        "upstream": upstream_version,
        "status": state,
        "changed": changed,
    }


def main(argv: list[str] | None = None) -> int:
    """Run the comparison and print `key=value` lines, also appending them to --github-output."""
    parser = argparse.ArgumentParser(description="Compare the pinned rules with an upstream tree by content.")
    parser.add_argument("--pinned", default=".rules/upstream.json", help="the vendored upstream manifest")
    parser.add_argument("--source", help="the upstream tree to compare with, as a directory")
    parser.add_argument("--github-output", help="a file to append the same key=value lines to")
    arguments = parser.parse_args(argv)
    try:
        pinned = _read_json(Path(arguments.pinned))
        if arguments.source:
            result = compare(pinned, Path(arguments.source))
        else:
            digest, _ = pinned_digest(pinned)
            result = {"pinned": str(pinned.get("version", "")), "digest": digest, "status": "unknown"}
        lines = [f"{key}={value}" for key, value in result.items()]
        for line in lines:
            print(line)
        if arguments.github_output:
            with open(arguments.github_output, "a", encoding="utf-8") as handle:
                handle.write("\n".join(lines) + "\n")
    except DriftError as error:
        print(f"FAIL {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
