"""Case 1: khoảng cách giữa hai toạ độ GPS (nền tảng cho khử trùng và cảnh báo)."""
import math

import pytest

from roaddamage.geo import haversine_m


def test_same_point_is_zero():
    assert haversine_m(10.7769, 106.7009, 10.7769, 106.7009) == 0.0


def test_one_millidegree_of_latitude_is_about_111_metres():
    d = haversine_m(10.0, 106.0, 10.001, 106.0)
    assert d == pytest.approx(111.2, abs=1.0)


def test_one_degree_of_longitude_at_equator_is_about_111_km():
    d = haversine_m(0.0, 100.0, 0.0, 101.0)
    assert d == pytest.approx(111_195, rel=0.001)


def test_longitude_shrinks_with_latitude():
    equator = haversine_m(0.0, 106.0, 0.0, 106.001)
    hcm = haversine_m(10.78, 106.0, 10.78, 106.001)
    assert hcm == pytest.approx(equator * math.cos(math.radians(10.78)), rel=0.001)


def test_distance_is_symmetric():
    a = haversine_m(10.72, 106.71, 10.80, 106.66)
    b = haversine_m(10.80, 106.66, 10.72, 106.71)
    assert a == pytest.approx(b)


@pytest.mark.parametrize("lat,lng", [(91, 0), (-91, 0), (0, 181), (0, -181), (float("nan"), 0)])
def test_invalid_coordinates_raise(lat, lng):
    with pytest.raises(ValueError):
        haversine_m(lat, lng, 0.0, 0.0)
