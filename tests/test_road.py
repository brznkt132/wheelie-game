"""Tests for road scrolling and suspension surface input."""

import pytest

from game.road import Road


def test_road_scrolls_with_positive_distance() -> None:
    road = Road()
    road.update(3.0)
    assert road.distance_m == pytest.approx(3.0)
    assert road.marking_offset_px > 0.0


def test_road_rejects_negative_distance() -> None:
    road = Road()
    with pytest.raises(ValueError):
        road.update(-0.1)


def test_road_bump_input_is_bounded() -> None:
    road = Road()
    for _ in range(200):
        road.update(0.13)
        assert abs(road.bump_acceleration_mps2) <= 1.15
