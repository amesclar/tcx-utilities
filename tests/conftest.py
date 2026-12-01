"""Builders for the hand-written TCX fixtures the tests parse."""

import pytest

NS = "http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"


def tcx_text(activity_id="2026-10-06T07:00:00Z", trackpoints=()):
    """Return a minimal TCX document holding `trackpoints`."""
    points = []
    for point in trackpoints:
        parts = [f"        <Time>{point['time']}</Time>"]
        if point.get("heart_rate") is not None:
            parts.append(f"        <HeartRateBpm><Value>{point['heart_rate']}</Value></HeartRateBpm>")
        if point.get("lat") is not None and point.get("lon") is not None:
            parts.append(
                "        <Position>"
                f"<LatitudeDegrees>{point['lat']}</LatitudeDegrees>"
                f"<LongitudeDegrees>{point['lon']}</LongitudeDegrees>"
                "</Position>"
            )
        points.append("      <Trackpoint>\n" + "\n".join(parts) + "\n      </Trackpoint>")
    identifier = f"<Id>{activity_id}</Id>" if activity_id else ""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<TrainingCenterDatabase xmlns="{NS}">\n'
        f'  <Activities><Activity Sport="Running">{identifier}\n'
        "    <Lap><Track>\n" + "\n".join(points) + "\n    </Track></Lap>\n"
        "  </Activity></Activities>\n"
        "</TrainingCenterDatabase>\n"
    )


@pytest.fixture
def write_tcx(tmp_path):
    """Write a TCX document into the test's temporary directory and return its path."""

    def _write(name="activity.tcx", activity_id="2026-10-06T07:00:00Z", trackpoints=()):
        path = tmp_path / name
        path.write_text(tcx_text(activity_id, trackpoints), encoding="utf-8")
        return path

    return _write


@pytest.fixture
def two_points():
    """Two trackpoints: one with heart rate and a position, one with neither."""
    return [
        {"time": "2026-10-06T07:00:00Z", "heart_rate": 140, "lat": 48.213993, "lon": -122.729362},
        {"time": "2026-10-06T07:01:00Z"},
    ]
