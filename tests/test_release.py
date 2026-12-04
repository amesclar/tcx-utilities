"""The release is cut by CI from `VERSION` and its notes, so the wiring is read back here (SCRUM-493)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / ".github" / "workflows" / "release.yml"
VERSION = ROOT / "VERSION"


def release_text() -> str:
    return RELEASE.read_text(encoding="utf-8")


def test_the_release_runs_on_the_release_branch():
    text = release_text()
    assert "branches: [master]" in text
    assert "workflow_dispatch:" in text, "a release that cannot be cut by hand is a release nobody can retry"


def test_the_tag_is_the_version_file_and_nothing_else():
    text = release_text()
    assert "< VERSION" in text, "the workflow does not read VERSION"
    assert 'tag="v${version}"' in text
    assert 'git tag -a "${tag}" --file "$notes"' in text, "the notes are not the tag message"


def test_the_notes_file_the_current_version_needs_exists():
    version = VERSION.read_text(encoding="utf-8").strip()
    notes = ROOT / "release-notes" / f"{version.replace('.', '-')}.md"
    assert notes.is_file(), f"VERSION says {version} and there is no {notes.relative_to(ROOT)}"


def test_an_existing_tag_is_a_no_op_rather_than_a_failure():
    text = release_text()
    assert "rev-parse -q --verify" in text
    assert "already exists" in text


def test_the_job_can_push_a_tag_and_has_a_committer_identity():
    text = release_text()
    assert "contents: write" in text
    assert "user.email" in text, "a runner has no identity and `git tag -a` refuses without one"
