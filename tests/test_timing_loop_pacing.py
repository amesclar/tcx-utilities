"""Tests for the loop-waypoint matcher and its command line."""

import math
from datetime import datetime, timezone

import pytest

from tcx_utilities.shared import TcxActivity, Trackpoint
from tcx_utilities.timing_loop_pacing import (
    REFERENCE_TABLE,
    _activity_sort_time,
    build_parser,
    format_elapsed_time,
    haversine_distance_ft,
    main,
    match_waypoints,
    print_location_table,
    print_reference_table,
)

UTC = timezone.utc
START = datetime(2026, 10, 6, 7, tzinfo=UTC)


def loop_track(count):
    """A synthetic out-and-back track that passes the reference turn-around at its midpoint."""
    points = []
    for index in range(count):
        phase = index / (count - 1)
        dip = math.sin(math.pi * phase)
        points.append(
            {
                "time": f"2026-10-06T07:{index // 60:02d}:{index % 60:02d}Z",
                "lat": round(48.213993 - 0.003876 * dip, 6),
                "lon": round(-122.729362 - 0.001435 * dip, 6),
            }
        )
    return points


def positions_from(trackpoints):
    return [
        (datetime(2026, 10, 6, 7, 0, index, tzinfo=UTC), point["lat"], point["lon"])
        for index, point in enumerate(trackpoints)
    ]


def test_haversine_is_zero_for_the_same_point():
    assert haversine_distance_ft(48.2, -122.7, 48.2, -122.7) == pytest.approx(0.0, abs=1e-6)


def test_haversine_matches_a_degree_of_latitude():
    assert haversine_distance_ft(48.0, -122.7, 49.0, -122.7) == pytest.approx(364_800, rel=0.01)


@pytest.mark.parametrize(
    ("seconds", "expected"),
    [(0, "0:00:00"), (59.6, "0:01:00"), (3661, "1:01:01"), (-5, "0:00:00"), (36000, "10:00:00")],
)
def test_format_elapsed_time(seconds, expected):
    assert format_elapsed_time(seconds) == expected


def test_match_waypoints_without_positions():
    assert match_waypoints([]) == []


def test_match_waypoints_with_a_short_track_uses_the_nearest_point():
    rows = match_waypoints(positions_from(loop_track(5)))
    assert [row["where"] for row in rows] == [waypoint[0] for waypoint in REFERENCE_TABLE]
    assert all(row["diff_ft"] >= 0 for row in rows)


def test_match_waypoints_splits_a_long_track_at_the_turn_around():
    rows = match_waypoints(positions_from(loop_track(40)))
    assert len(rows) == len(REFERENCE_TABLE)
    assert rows[0]["when"] == "0:00:00"
    assert rows[3]["where"] == "Turn Around"
    assert rows[3]["diff_ft"] < 100


def test_match_waypoints_measures_elapsed_time_from_the_start_time():
    rows = match_waypoints(positions_from(loop_track(40)), START.replace(hour=6))
    assert rows[0]["when"] == "1:00:00"


def test_match_waypoints_clamps_a_start_time_after_the_track():
    rows = match_waypoints(positions_from(loop_track(40)), START.replace(hour=8))
    assert rows[0]["when"] == "0:00:00"


def test_activity_sort_time_prefers_the_requested_start(tmp_path):
    activity = TcxActivity(path=tmp_path / "ride.tcx", activity_time=START, trackpoints=())
    requested = datetime(2026, 10, 6, 9, tzinfo=UTC)
    assert _activity_sort_time(activity, requested) == requested


def test_activity_sort_time_falls_back_to_positions_then_the_activity_time(tmp_path):
    points = (Trackpoint(time=START, latitude=1.0, longitude=2.0),)
    with_positions = TcxActivity(path=tmp_path / "ride.tcx", activity_time=None, trackpoints=points)
    assert _activity_sort_time(with_positions, None) == START
    without = TcxActivity(path=tmp_path / "empty.tcx", activity_time=None, trackpoints=())
    assert _activity_sort_time(without, None) is None


def test_print_reference_table_lists_every_waypoint(capsys):
    print_reference_table()
    printed = capsys.readouterr().out
    assert printed.startswith("Reference Table")
    for where, _when, _lat, _lon in REFERENCE_TABLE:
        assert where in printed


def test_print_location_table_formats_rows(capsys):
    print_location_table([{"where": "Start", "when": "0:00:00", "lat": 48.2, "long": -122.7, "diff_ft": 1.234}])
    assert "Start\t0:00:00\t48.200000\t-122.700000\t1.2" in capsys.readouterr().out


def test_main_prints_the_reference_and_location_tables(write_tcx, capsys):
    path = write_tcx(trackpoints=loop_track(40))
    assert main(["--data-file", str(path)]) == 0
    printed = capsys.readouterr().out
    assert "Reference Table" in printed
    assert "Position Difference" in printed


def test_main_reports_a_track_without_gps(write_tcx, capsys):
    path = write_tcx(trackpoints=[{"time": "2026-10-06T07:00:00Z", "heart_rate": 120}])
    assert main(["--data-file", str(path)]) == 0
    assert "No GPS position data found" in capsys.readouterr().out


def test_main_reports_a_missing_directory(tmp_path, capsys):
    assert main(["--data-dir", str(tmp_path / "nowhere")]) == 1
    assert "Data directory not found" in capsys.readouterr().out


def test_build_parser_describes_the_tool():
    assert "loop waypoint" in build_parser().description.lower()
