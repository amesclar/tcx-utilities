"""Tests for the shared TCX parsing and CLI helpers."""

import argparse
from datetime import datetime, timezone
from pathlib import Path

import pytest

from tcx_utilities.shared import (
    TcxActivity,
    Trackpoint,
    add_common_arguments,
    datetime_sort_key,
    load_tcx,
    parse_start_time,
    parse_time,
    resolve_tcx_files,
)

UTC = timezone.utc


def test_parse_time_accepts_a_zulu_suffix():
    assert parse_time("2026-10-06T07:00:00Z") == datetime(2026, 10, 6, 7, tzinfo=UTC)


def test_parse_time_accepts_an_offset():
    assert parse_time("2026-10-06T09:00:00+02:00") == datetime(2026, 10, 6, 7, tzinfo=UTC)


def test_parse_time_makes_a_naive_stamp_utc():
    assert parse_time("2026-10-06T07:00:00") == datetime(2026, 10, 6, 7, tzinfo=UTC)


def test_parse_time_rejects_garbage():
    with pytest.raises(ValueError):
        parse_time("not a timestamp")


def test_load_tcx_reads_heart_rate_and_position(write_tcx, two_points):
    activity = load_tcx(write_tcx(trackpoints=two_points))
    assert activity.activity_time == datetime(2026, 10, 6, 7, tzinfo=UTC)
    first, second = activity.trackpoints
    assert first.heart_rate == 140
    assert (first.latitude, first.longitude) == (48.213993, -122.729362)
    assert second.heart_rate is None
    assert second.latitude is None and second.longitude is None


def test_load_tcx_skips_a_trackpoint_without_a_time(write_tcx):
    assert load_tcx(write_tcx(trackpoints=[{"time": "", "heart_rate": 100}])).trackpoints == ()


def test_load_tcx_ignores_values_it_cannot_parse(write_tcx):
    path = write_tcx(
        activity_id="nonsense",
        trackpoints=[{"time": "2026-10-06T07:00:00Z", "heart_rate": "fast", "lat": "north", "lon": "west"}],
    )
    activity = load_tcx(path)
    assert activity.activity_time is None
    (point,) = activity.trackpoints
    assert point.heart_rate is None
    assert point.latitude is None and point.longitude is None


def test_load_tcx_without_an_identifier_has_no_activity_time(write_tcx):
    assert load_tcx(write_tcx(activity_id=None)).activity_time is None


def test_activity_properties_drop_incomplete_points(tmp_path):
    points = (
        Trackpoint(time=datetime(2026, 10, 6, 7, tzinfo=UTC), heart_rate=120, latitude=1.0, longitude=2.0),
        Trackpoint(time=datetime(2026, 10, 6, 8, tzinfo=UTC)),
    )
    activity = TcxActivity(path=tmp_path / "ride.tcx", activity_time=None, trackpoints=points)
    assert activity.heart_rate_samples == [(points[0].time, 120)]
    assert activity.positions == [(points[0].time, 1.0, 2.0)]


def test_resolve_tcx_files_takes_explicit_paths(tmp_path):
    path = tmp_path / "a.tcx"
    path.write_text("<x/>", encoding="utf-8")
    assert resolve_tcx_files([str(path)], tmp_path) == [path]


def test_resolve_tcx_files_names_the_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError, match="gone.tcx"):
        resolve_tcx_files([str(tmp_path / "gone.tcx")], tmp_path)


def test_resolve_tcx_files_rejects_a_missing_directory(tmp_path):
    with pytest.raises(FileNotFoundError, match="Data directory not found"):
        resolve_tcx_files(None, tmp_path / "nowhere")


def test_resolve_tcx_files_rejects_an_empty_directory(tmp_path):
    with pytest.raises(FileNotFoundError, match="No .tcx files"):
        resolve_tcx_files(None, tmp_path)


def test_resolve_tcx_files_sorts_the_directory_case_insensitively(tmp_path):
    for name in ("b.tcx", "A.tcx", "notes.txt"):
        (tmp_path / name).write_text("<x/>", encoding="utf-8")
    assert [path.name for path in resolve_tcx_files(None, tmp_path)] == ["A.tcx", "b.tcx"]


def test_parse_start_time_without_a_value():
    assert parse_start_time(None) is None


def test_parse_start_time_with_a_value():
    assert parse_start_time("2026-10-06T07:00:00Z") == datetime(2026, 10, 6, 7, tzinfo=UTC)


def test_datetime_sort_key_orders_aware_naive_and_missing():
    aware = datetime(2026, 10, 6, 7, tzinfo=UTC)
    naive = datetime(2026, 10, 6, 7)
    assert datetime_sort_key(aware, "a") == (aware, "a")
    assert datetime_sort_key(naive, "b") == (naive.replace(tzinfo=UTC), "b")
    assert datetime_sort_key(None, "c") == (datetime.min.replace(tzinfo=UTC), "c")


def test_add_common_arguments_sets_the_documented_defaults():
    args = add_common_arguments(argparse.ArgumentParser()).parse_args([])
    assert args.data_file is None
    assert args.data_dir == str(Path("data"))
    assert args.start_time is None
