"""Headless tests for the sprung electric enduro simulation."""

import pytest

from config import physics
from game.bike import Bike, BikeState


def step(bike: Bike, frames: int, *, throttle: bool = False, brake: bool = False) -> None:
    for _ in range(frames):
        bike.update(
            physics.FIXED_DT,
            throttle=throttle,
            brake=brake,
        )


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
    step(bike, 30, throttle=True)
    assert bike.angle_rad > starting_angle


def test_throttle_accelerates_during_wheelie() -> None:
    bike = Bike()
    bike.state = BikeState.WHEELIE
    bike.speed_mps = 8.0
    starting_speed = bike.speed_mps
    step(bike, 30, throttle=True)
    assert bike.speed_mps > starting_speed
    assert bike.wheelie_distance_m > 0.0


def test_brake_slows_bike_during_wheelie_and_lowers_front() -> None:
    bike = Bike()
    bike.state = BikeState.WHEELIE
    bike.speed_mps = 10.0
    bike.angle_rad = 0.5
    starting_speed = bike.speed_mps
    starting_angle = bike.angle_rad
    step(bike, 10, brake=True)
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


def test_wheel_rotation_matches_travelled_distance() -> None:
    bike = Bike()
    step(bike, 120, throttle=True)
    expected = bike.distance_m / physics.WHEEL_RADIUS_M
    assert bike.wheel_rotation_rad == pytest.approx(expected)


def test_braking_compresses_front_suspension() -> None:
    bike = Bike()
    bike.speed_mps = 14.0
    initial = bike.front_suspension_m
    step(bike, 90, brake=True)
    assert bike.front_suspension_m > initial


def test_acceleration_loads_rear_suspension_and_extends_fork() -> None:
    bike = Bike()
    front_initial = bike.front_suspension_m
    rear_initial = bike.rear_suspension_m
    step(bike, 120, throttle=True)
    assert bike.rear_suspension_m > rear_initial
    assert bike.front_suspension_m < front_initial


def test_braking_loads_front_and_unloads_rear_shock() -> None:
    bike = Bike()
    bike.speed_mps = 14.0
    rear_initial = bike.rear_suspension_m
    step(bike, 90, brake=True)
    assert bike.rear_suspension_m < rear_initial


def test_acceleration_moves_rider_back() -> None:
    bike = Bike()
    step(bike, 90, throttle=True)
    assert bike.rider_lean_rad < 0.0


def test_braking_moves_rider_forward() -> None:
    bike = Bike()
    bike.speed_mps = 15.0
    step(bike, 40, brake=True)
    assert bike.rider_lean_rad > 0.0


def test_wheelie_makes_rider_crouch() -> None:
    bike = Bike()
    bike.state = BikeState.WHEELIE
    bike.speed_mps = 12.0
    initial = bike.rider_crouch
    step(bike, 90, throttle=True)
    assert bike.rider_crouch > initial


def test_road_bump_excites_suspension() -> None:
    bike = Bike()
    step(bike, 60)
    before = bike.front_suspension_m
    for _ in range(40):
        bike.update(
            physics.FIXED_DT,
            throttle=False,
            brake=False,
            road_bump_mps2=1.1,
        )
    assert bike.front_suspension_m != pytest.approx(before)


def test_suspension_stays_inside_travel_limits() -> None:
    bike = Bike()
    for _ in range(2_000):
        bike.update(
            physics.FIXED_DT,
            throttle=True,
            brake=False,
            road_bump_mps2=1.15,
        )
    assert 0.008 <= bike.front_suspension_m <= physics.FRONT_SUSPENSION_MAX_TRAVEL_M
    assert 0.008 <= bike.rear_suspension_m <= physics.REAR_SUSPENSION_MAX_TRAVEL_M


def test_landing_impulse_reaches_both_suspension_units() -> None:
    bike = Bike()
    bike.state = BikeState.WHEELIE
    bike.angle_rad = 0.01
    bike.angular_velocity_rad_s = -1.0
    bike.speed_mps = 8.0
    bike.update(physics.FIXED_DT, throttle=False, brake=True)
    assert bike.state is BikeState.RIDING
    assert bike.front_suspension_velocity_mps > 0.0
    assert bike.rear_suspension_velocity_mps > 0.0


def test_wheelie_angle_stays_within_safety_limit() -> None:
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
    step(bike, 10, brake=True)
    assert bike.angle_rad < physics.MAX_WHEELIE_ANGLE_RAD
    assert bike.state is BikeState.WHEELIE


@pytest.mark.parametrize("dt", [0.0, -0.01, float("inf"), float("nan")])
def test_update_rejects_invalid_timestep(dt: float) -> None:
    bike = Bike()
    with pytest.raises(ValueError):
        bike.update(dt, throttle=False, brake=False)


@pytest.mark.parametrize("bump", [float("inf"), float("nan")])
def test_update_rejects_invalid_road_input(bump: float) -> None:
    bike = Bike()
    with pytest.raises(ValueError):
        bike.update(
            physics.FIXED_DT,
            throttle=False,
            brake=False,
            road_bump_mps2=bump,
        )
