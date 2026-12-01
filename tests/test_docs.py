"""The documentation rule as a test: the index, the fixed titles, the size limit, the links."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
README = ROOT / "README.md"
REQUIREMENTS = DOCS / "product-requirements.md"
README_LIMIT = 15_000

# The titles .rules/local/documentation.md fixes. A new section edits both, in one change.
TITLES = [
    "summary",
    "tcx input",
    "command line",
    "heart rate summary",
    "loop pacing",
    "versioning",
    "packaging",
    "quality and security checks",
    "testing and documentation",
]

LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def pages():
    return sorted(DOCS.glob("*.md"))


def test_the_index_exists():
    assert (DOCS / "README.md").is_file()


def test_every_page_is_linked_from_the_index():
    index = (DOCS / "README.md").read_text(encoding="utf-8")
    unlisted = [page.name for page in pages() if page.name != "README.md" and page.name not in index]
    assert unlisted == [], f"docs pages missing from the index: {unlisted}"


def test_requirements_headings_use_the_declared_titles():
    text = REQUIREMENTS.read_text(encoding="utf-8")
    headings = [line[2:].strip() for line in text.splitlines() if line.startswith("# ")]
    assert headings, "product-requirements.md has no sections"
    assert [heading for heading in headings if heading not in TITLES] == []


def test_the_readme_stays_under_its_limit():
    assert README.stat().st_size < README_LIMIT


def test_every_relative_link_resolves():
    broken = []
    for page in [README, *pages()]:
        for target in LINK.findall(page.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if not (page.parent / target.split("#")[0]).resolve().exists():
                broken.append(f"{page.relative_to(ROOT)} -> {target}")
    assert broken == []
