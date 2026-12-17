"""Headless tests for the basic straight-line bike model."""

import pytest

from config import physics
from game.bike import Bike


def test_throttle_increases_speed_and_distance() -> None:
    bike = Bike()

    bike.update(physics.FIXED_DT, throttle=True, brake=False)

    assert bike.speed_mps > 0.0
    assert bike.distance_m > 0.0


def test_brake_slows_bike_without_reversing() -> None:
    bike = Bike()
    bike.speed_mps = 5.0

    bike.update(1.0, throttle=False, brake=True)

    assert bike.speed_mps == 0.0
    assert bike.distance_m > 0.0


def test_throttle_cannot_exceed_maximum_speed() -> None:
    bike = Bike()

    for _ in range(10_000):
        bike.update(physics.FIXED_DT, throttle=True, brake=False)

    assert bike.speed_mps == physics.MAX_SPEED_MPS


def test_coasting_reduces_speed() -> None:
    bike = Bike()
    bike.speed_mps = 8.0

    bike.update(physics.FIXED_DT, throttle=False, brake=False)

    assert 0.0 < bike.speed_mps < 8.0


@pytest.mark.parametrize("dt", [0.0, -0.01, float("inf"), float("nan")])
def test_update_rejects_invalid_timestep(dt: float) -> None:
    bike = Bike()

    with pytest.raises(ValueError):
        bike.update(dt, throttle=False, brake=False)
