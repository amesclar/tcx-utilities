"""The security automation is wired, and the check name branch protection requires is written down (SCRUM-439).

Since SCRUM-489 every action is pinned to a commit, because a floating tag is a dependency that moves
without a commit here.

Read as text: the repository has no YAML dependency, and these files are short enough that a substring is
the honest check. Each assertion fails when the thing it names is removed or renamed.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
PINNED = re.compile(r"^\s*(?:-\s+)?uses:\s+([^@\s]+)@([0-9a-f]{40})\s+#\s+(v\d+\.\d+\.\d+)\s*$")
CODEQL = ROOT / ".github" / "workflows" / "codeql.yml"
DEPENDABOT = ROOT / ".github" / "dependabot.yml"
SECURITY_RULE = ROOT / ".rules" / "local" / "security.md"


def test_codeql_analyses_python_on_the_branches_that_matter():
    text = CODEQL.read_text(encoding="utf-8")
    assert "name: CodeQL" in text
    assert "language: [python]" in text
    for branch in ("develop", "master"):
        assert branch in text, f"CodeQL does not run on {branch}"
    assert "cron:" in text, "CodeQL has no schedule, so a new query never runs on unchanged code"
    assert "security-events: write" in text, "CodeQL cannot upload its results"


def test_the_codeql_check_name_is_the_one_written_down():
    """SCRUM-433 requires this name verbatim; a rename here has to reach the rule in the same change."""
    check = "Analyze (python)"
    assert "Analyze (${{ matrix.language }})" in CODEQL.read_text(encoding="utf-8")
    assert check in SECURITY_RULE.read_text(encoding="utf-8")


def test_dependabot_watches_pip_and_the_action_pins():
    text = DEPENDABOT.read_text(encoding="utf-8")
    assert "package-ecosystem: pip" in text
    assert "package-ecosystem: github-actions" in text
    assert text.count("interval: weekly") == 2
    assert text.count("target-branch: develop") == 2, "an update would open against the release branch"
    assert "open-pull-requests-limit:" in text


def test_every_action_is_pinned_to_a_commit_and_names_its_version():
    """A floating tag can move between two runs of the same commit, and Dependabot never jumps a major."""
    unpinned = []
    for path in WORKFLOWS:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if "uses:" in line and not PINNED.match(line):
                unpinned.append(f"{path.name}:{number}: {line.strip()}")
    assert unpinned == [], f"actions that are not a commit with their version beside it: {unpinned}"


def test_dependabot_reads_the_compiled_development_pins():
    """The pip ecosystem watches the directory requirements-dev.txt is in; there is no runtime file."""
    text = DEPENDABOT.read_text(encoding="utf-8")
    assert "directory: /\n" in text
    assert (ROOT / "requirements-dev.txt").is_file()
    assert not (ROOT / "requirements.txt").exists(), "a runtime manifest was invented"
