"""The two top-level wrappers, run the way the console entry points run them."""

import runpy
import sys

import pytest


@pytest.mark.parametrize(
    ("script", "expected"),
    [("heart_rate_extractor.py", "Max HR"), ("timing_loop_pacing.py", "Reference Table")],
)
def test_wrapper_runs_main(write_tcx, monkeypatch, capsys, script, expected):
    path = write_tcx(
        trackpoints=[{"time": "2026-10-06T07:00:00Z", "heart_rate": 150, "lat": 48.213993, "lon": -122.729362}]
    )
    monkeypatch.setattr(sys, "argv", [script, "--data-file", str(path)])
    with pytest.raises(SystemExit) as exit_info:
        runpy.run_path(script, run_name="__main__")
    assert exit_info.value.code == 0
    assert expected in capsys.readouterr().out
