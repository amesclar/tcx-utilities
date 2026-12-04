"""The upstream comparison is by content, so a release that changes no rule stays quiet (SCRUM-486)."""

import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import rules_drift  # noqa: E402

CORE = {"01-git.md": "# git\n\nA ticket first.\n", "02-tests.md": "# tests\n\nGates exit 0.\n"}
PROFILE = {"profiles/python-cli.md": "# python-cli\n\nruff check .\n"}
PARAMS = {"project_key": {"type": "string", "required": True}}


def write_upstream(root, version="0.2.1", core=None, profile=None, params=None):
    """Write an upstream tree the way a tag ships it, and return its manifest."""
    core = CORE if core is None else core
    profile = PROFILE if profile is None else profile
    (root / "core").mkdir(parents=True, exist_ok=True)
    (root / "profiles").mkdir(parents=True, exist_ok=True)
    for name, text in core.items():
        (root / "core" / name).write_text(text, encoding="utf-8")
    for name, text in profile.items():
        (root / name).write_text(text, encoding="utf-8")
    manifest = {
        "version": version,
        "generator": "0.1.0",
        "core": sorted(core),
        "profiles": sorted(Path(name).stem for name in profile),
        "overridable": ["docs"],
        "params": PARAMS if params is None else params,
    }
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return manifest


def pinned_from(manifest, upstream_root):
    """Return the manifest `sync` would write for `upstream_root`, which is what the job compares with."""
    files = {f".rules/core/{name}": rules_drift._sha256(upstream_root / "core" / name) for name in manifest["core"]}
    profile = f"profiles/{manifest['profiles'][0]}.md"
    files[".rules/stack.md"] = rules_drift._sha256(upstream_root / profile)
    return {
        **manifest,
        "url": "https://example.invalid/rules",
        "ref": f"v{manifest['version']}",
        "profile": profile,
        "files": files,
    }


def test_the_pinned_copy_matches_the_tree_it_came_from(tmp_path):
    manifest = write_upstream(tmp_path)
    result = rules_drift.compare(pinned_from(manifest, tmp_path), tmp_path)
    assert result["status"] == "level"
    assert result["changed"] == []


def test_a_newer_tag_that_ships_the_same_rules_is_not_a_change(tmp_path):
    """The v0.2.1 case: a release of release tooling alone must not ask for a re-pin."""
    manifest = write_upstream(tmp_path)
    pinned = pinned_from(manifest, tmp_path)
    write_upstream(tmp_path, version="0.2.2")
    result = rules_drift.compare(pinned, tmp_path)
    assert result["status"] == "same-content"
    assert result["changed"] == []


def test_a_changed_rule_file_is_reported_by_name(tmp_path):
    manifest = write_upstream(tmp_path)
    pinned = pinned_from(manifest, tmp_path)
    write_upstream(tmp_path, version="0.2.2", core={**CORE, "01-git.md": "# git\n\nA ticket first, always.\n"})
    result = rules_drift.compare(pinned, tmp_path)
    assert result["status"] == "different"
    assert result["changed"] == ["core/01-git.md"]


def test_a_changed_profile_is_reported(tmp_path):
    manifest = write_upstream(tmp_path)
    pinned = pinned_from(manifest, tmp_path)
    write_upstream(tmp_path, version="0.2.2", profile={"profiles/python-cli.md": "# python-cli\n\nruff format .\n"})
    result = rules_drift.compare(pinned, tmp_path)
    assert result["status"] == "different"
    assert result["changed"] == ["profiles/python-cli.md"]


def test_a_changed_parameter_is_reported_even_when_every_file_is_identical(tmp_path):
    """A new required parameter breaks `sync` without changing a rule file, so it has to count."""
    manifest = write_upstream(tmp_path)
    pinned = pinned_from(manifest, tmp_path)
    write_upstream(tmp_path, version="0.2.2", params={**PARAMS, "tracker": {"type": "string", "required": True}})
    result = rules_drift.compare(pinned, tmp_path)
    assert result["status"] == "different"
    assert result["changed"] == ["manifest"]


def test_a_pinned_manifest_without_a_core_hash_is_an_error(tmp_path):
    manifest = write_upstream(tmp_path)
    pinned = pinned_from(manifest, tmp_path)
    del pinned["files"][".rules/core/01-git.md"]
    with pytest.raises(rules_drift.DriftError, match="does not hash"):
        rules_drift.pinned_digest(pinned)


def test_the_command_writes_the_status_to_the_github_output(tmp_path):
    manifest = write_upstream(tmp_path)
    (tmp_path / "pinned.json").write_text(json.dumps(pinned_from(manifest, tmp_path)), encoding="utf-8")
    output = tmp_path / "out"
    assert (
        rules_drift.main(
            ["--pinned", str(tmp_path / "pinned.json"), "--source", str(tmp_path), "--github-output", str(output)]
        )
        == 0
    )
    written = dict(line.split("=", 1) for line in output.read_text(encoding="utf-8").splitlines())
    assert written["status"] == "level"
    assert written["pinned"] == "0.2.1"
