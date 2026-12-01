"""Tests for the heart-rate summary and its command line."""

from datetime import datetime, timezone
from pathlib import Path

import pytest

from tcx_utilities.heart_rate_extractor import (
    HeartRateSummary,
    build_parser,
    format_heart_rate_line,
    main,
    summarize_heart_rate,
)
from tcx_utilities.shared import TcxActivity, Trackpoint, load_tcx

UTC = timezone.utc
START = datetime(2026, 10, 6, 7, tzinfo=UTC)


def test_summary_reports_max_average_and_when(write_tcx):
    path = write_tcx(
        trackpoints=[
            {"time": "2026-10-06T07:00:00Z", "heart_rate": 120},
            {"time": "2026-10-06T07:01:00Z", "heart_rate": 160},
            {"time": "2026-10-06T07:02:00Z", "heart_rate": 140},
        ]
    )
    summary = summarize_heart_rate(load_tcx(path))
    assert summary.max_hr == 160
    assert summary.avg_hr == pytest.approx(140.0)
    assert summary.max_time == datetime(2026, 10, 6, 7, 1, tzinfo=UTC)
    assert summary.sort_time == summary.max_time


def test_summary_honours_a_start_time(write_tcx):
    path = write_tcx(
        trackpoints=[
            {"time": "2026-10-06T07:00:00Z", "heart_rate": 120},
            {"time": "2026-10-06T07:01:00Z", "heart_rate": 160},
            {"time": "2026-10-06T07:02:00Z", "heart_rate": 140},
        ]
    )
    summary = summarize_heart_rate(load_tcx(path), datetime(2026, 10, 6, 7, 1, tzinfo=UTC))
    assert summary.max_hr == 160
    assert summary.avg_hr == pytest.approx(150.0)


def test_summary_ignores_every_sample_before_the_start_time(write_tcx):
    path = write_tcx(trackpoints=[{"time": "2026-10-06T07:00:00Z", "heart_rate": 120}])
    summary = summarize_heart_rate(load_tcx(path), datetime(2026, 10, 6, 8, tzinfo=UTC))
    assert summary.max_hr is None and summary.avg_hr is None
    assert summary.sort_time == datetime(2026, 10, 6, 7, tzinfo=UTC)


def test_summary_without_samples_has_no_numbers(tmp_path):
    summary = summarize_heart_rate(TcxActivity(path=tmp_path / "empty.tcx", activity_time=None, trackpoints=()))
    assert summary.max_hr is None and summary.avg_hr is None and summary.max_time is None
    assert summary.sort_time is None


def test_summary_falls_back_to_the_activity_time(tmp_path):
    activity = TcxActivity(path=tmp_path / "ride.tcx", activity_time=START, trackpoints=())
    assert summarize_heart_rate(activity).sort_time == START


def test_summary_falls_back_to_the_first_position(tmp_path):
    points = (Trackpoint(time=START, latitude=1.0, longitude=2.0),)
    activity = TcxActivity(path=tmp_path / "ride.tcx", activity_time=None, trackpoints=points)
    assert summarize_heart_rate(activity).sort_time == START


def test_format_line_with_numbers():
    summary = HeartRateSummary(path=Path("ride.tcx"), max_hr=160, avg_hr=140.0, max_time=START, sort_time=START)
    assert format_heart_rate_line(summary) == "ride.tcx: Max HR = 160 (at 2026-10-06T07:00:00+00:00), Avg HR = 140.0"


def test_format_line_without_numbers():
    summary = HeartRateSummary(path=Path("ride.tcx"), max_hr=None, avg_hr=None, max_time=None, sort_time=None)
    assert format_heart_rate_line(summary) == "ride.tcx: No heart rate data found"


def test_format_line_without_a_max_time():
    summary = HeartRateSummary(path=Path("ride.tcx"), max_hr=160, avg_hr=140.0, max_time=None, sort_time=None)
    assert format_heart_rate_line(summary) == "ride.tcx: Max HR = 160 (at None), Avg HR = 140.0"


def test_main_prints_one_line_per_file_earliest_first(write_tcx, capsys):
    later = write_tcx("a.tcx", trackpoints=[{"time": "2026-10-06T07:00:00Z", "heart_rate": 150}])
    earlier = write_tcx("b.tcx", trackpoints=[{"time": "2026-10-05T07:00:00Z", "heart_rate": 130}])
    assert main(["--data-file", str(later), str(earlier)]) == 0
    printed = capsys.readouterr().out.strip().splitlines()
    assert printed[0].startswith("b.tcx:")
    assert printed[1].startswith("a.tcx:")


def test_main_reports_a_missing_directory(tmp_path, capsys):
    assert main(["--data-dir", str(tmp_path / "nowhere")]) == 1
    assert "Data directory not found" in capsys.readouterr().out


def test_build_parser_describes_the_tool():
    assert "heart rate" in build_parser().description.lower()
