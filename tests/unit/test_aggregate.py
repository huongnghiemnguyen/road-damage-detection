"""Case 2: gom các lần thấy cùng một ổ gà thành một ổ gà chuẩn (khử trùng theo GPS)."""
import json
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from roaddamage.aggregate import Sighting, aggregate
from roaddamage.geo import haversine_m

T0 = datetime(2026, 11, 1, 8, 0, 0)
LAT, LNG = 10.7769, 106.7009
M = 1 / 111_195  # one metre of latitude in degrees


def s(i, dlat_m=0.0, cls="pothole", minutes=0):
    return Sighting(f"r{i}", LAT + dlat_m * M, LNG, cls, T0 + timedelta(minutes=minutes))


def test_empty_input_gives_no_potholes():
    assert aggregate([]) == []


def test_single_sighting_is_one_pothole_seen_once():
    result = aggregate([s(1)])
    assert len(result) == 1 and result[0].count == 1


def test_two_sightings_within_radius_merge_and_centroid_is_the_mean():
    result = aggregate([s(1, 0), s(2, 10)], radius_m=15)
    assert len(result) == 1
    assert result[0].count == 2
    assert result[0].lat == pytest.approx(LAT + 5 * M, abs=1e-9)


def test_two_sightings_beyond_radius_stay_separate():
    assert len(aggregate([s(1, 0), s(2, 16)], radius_m=15)) == 2


def test_different_class_at_same_place_is_not_merged():
    assert len(aggregate([s(1, 0, "pothole"), s(2, 0, "crack")])) == 2


def test_sighting_joins_the_nearest_cluster():
    # clusters at 0 m and 20 m; a new sighting at 12 m is within 15 m of both -> nearer is the 20 m one
    result = aggregate([s(1, 0, minutes=0), s(2, 20, minutes=1), s(3, 12, minutes=2)], radius_m=15)
    by_count = sorted(r.count for r in result)
    assert by_count == [1, 2]
    two = next(r for r in result if r.count == 2)
    assert set(two.report_ids) == {"r2", "r3"}


def test_result_does_not_depend_on_input_order():
    items = [s(1, 0, minutes=0), s(2, 5, minutes=1), s(3, 60, minutes=2), s(4, 64, minutes=3)]
    forward = aggregate(items)
    backward = aggregate(list(reversed(items)))
    assert [(p.count, p.report_ids) for p in forward] == [(p.count, p.report_ids) for p in backward]


def test_first_and_last_seen_come_from_the_timestamps():
    p = aggregate([s(1, 0, minutes=10), s(2, 3, minutes=5), s(3, 2, minutes=30)])[0]
    assert p.first_seen == T0 + timedelta(minutes=5)
    assert p.last_seen == T0 + timedelta(minutes=30)


def test_ids_are_stable_and_ordered_by_first_seen():
    result = aggregate([s(1, 0, minutes=5), s(2, 100, minutes=1)])
    assert [p.id for p in result] == ["P-0001", "P-0002"]
    assert result[0].first_seen < result[1].first_seen


@pytest.mark.parametrize("radius", [0, -5])
def test_radius_must_be_positive(radius):
    with pytest.raises(ValueError):
        aggregate([s(1)], radius_m=radius)


def test_mock_reports_aggregate_without_losing_any_sighting():
    path = Path(__file__).resolve().parents[2] / "demo" / "mock_reports.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    sightings = [
        Sighting(r["report_id"], r["lat"], r["lng"], d["class_name"], datetime.fromisoformat(r["timestamp"]))
        for r in data["reports"]
        for d in r["detections"]
    ]
    potholes = aggregate(sightings)
    assert sum(p.count for p in potholes) == len(sightings)
    assert 0 < len(potholes) <= len(sightings)
