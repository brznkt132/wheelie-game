"""Headless tests for riding and wheelie simulation."""

import pytest

from config import physics
from game.bike import Bike, BikeState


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


def test_pop_wheelie_requires_minimum_speed() -> None:
    bike = Bike()
    bike.update(
        physics.FIXED_DT,
        throttle=True,
        brake=False,
        pop_wheelie=True,
    )
    assert bike.state is BikeState.RIDING
    assert bike.angle_rad == 0.0


def test_pop_wheelie_starts_when_shift_and_throttle_are_pressed() -> None:
    bike = Bike()
    bike.speed_mps = physics.MIN_POP_SPEED_MPS
    bike.update(
        physics.FIXED_DT,
        throttle=True,
        brake=False,
        pop_wheelie=True,
    )
    assert bike.state is BikeState.WHEELIE
    assert bike.angular_velocity_rad_s > 0.0


def test_throttle_raises_front_during_wheelie() -> None:
    bike = Bike()
    bike.state = BikeState.WHEELIE
    bike.speed_mps = 8.0
    bike.angle_rad = 0.2
    starting_angle = bike.angle_rad
    for _ in range(30):
        bike.update(physics.FIXED_DT, throttle=True, brake=False)
    assert bike.angle_rad > starting_angle


def test_throttle_accelerates_during_wheelie() -> None:
    bike = Bike()
    bike.state = BikeState.WHEELIE
    bike.speed_mps = 8.0
    starting_speed = bike.speed_mps
    for _ in range(30):
        bike.update(physics.FIXED_DT, throttle=True, brake=False)
    assert bike.speed_mps > starting_speed
    assert bike.wheelie_distance_m > 0.0


def test_brake_slows_bike_during_wheelie_and_lowers_front() -> None:
    bike = Bike()
    bike.state = BikeState.WHEELIE
    bike.speed_mps = 10.0
    bike.angle_rad = 0.5
    starting_speed = bike.speed_mps
    starting_angle = bike.angle_rad
    for _ in range(10):
        bike.update(physics.FIXED_DT, throttle=False, brake=True)
    assert bike.speed_mps < starting_speed
    assert bike.angle_rad < starting_angle


def test_releasing_controls_allows_front_to_return_to_road() -> None:
    bike = Bike()
    bike.state = BikeState.WHEELIE
    bike.angle_rad = 0.12
    bike.angular_velocity_rad_s = -0.5
    for _ in range(120):
        bike.update(physics.FIXED_DT, throttle=False, brake=False)
        if bike.state is BikeState.RIDING:
            break
    assert bike.state is BikeState.RIDING
    assert bike.angle_rad == 0.0
    assert bike.angular_velocity_rad_s == 0.0


def test_wheelie_distance_only_accumulates_during_wheelie() -> None:
    bike = Bike()
    bike.speed_mps = 8.0
    bike.update(physics.FIXED_DT, throttle=True, brake=False)
    assert bike.wheelie_distance_m == 0.0
    bike.state = BikeState.WHEELIE
    bike.update(physics.FIXED_DT, throttle=False, brake=False)
    assert bike.wheelie_distance_m > 0.0


def test_wheelie_angle_stays_within_temporary_safety_limit() -> None:
    bike = Bike()
    bike.state = BikeState.WHEELIE
    bike.angle_rad = physics.MAX_WHEELIE_ANGLE_RAD - 0.01
    bike.angular_velocity_rad_s = 4.0
    bike.update(physics.FIXED_DT, throttle=True, brake=False)
    assert bike.angle_rad == physics.MAX_WHEELIE_ANGLE_RAD
    assert bike.angular_velocity_rad_s == 0.0


def test_brake_can_recover_from_wheelie_angle_limit() -> None:
    bike = Bike()
    bike.state = BikeState.WHEELIE
    bike.angle_rad = physics.MAX_WHEELIE_ANGLE_RAD
    for _ in range(10):
        bike.update(physics.FIXED_DT, throttle=False, brake=True)
    assert bike.angle_rad < physics.MAX_WHEELIE_ANGLE_RAD
    assert bike.state is BikeState.WHEELIE


@pytest.mark.parametrize("dt", [0.0, -0.01, float("inf"), float("nan")])
def test_update_rejects_invalid_timestep(dt: float) -> None:
    bike = Bike()
    with pytest.raises(ValueError):
        bike.update(dt, throttle=False, brake=False)
