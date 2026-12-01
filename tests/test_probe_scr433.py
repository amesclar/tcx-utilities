"""Scratch probe for SCRUM-433: this test must fail, so branch protection can be seen refusing a merge.

Deleted with the probe branch; it is never merged.
"""


def test_the_probe_fails_on_purpose() -> None:
    assert False, "SCRUM-433 probe: a failing check must block this pull request"
