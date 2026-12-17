"""Electric enduro motion and rear-wheel balance simulation."""

from __future__ import annotations

import math
from enum import Enum

from config import physics


class BikeState(str, Enum):
    """High-level riding mode."""

    RIDING = "riding"
    WHEELIE = "wheelie"


class Bike:
    """A responsive, parameter-driven electric dirt-bike model."""

    def __init__(self) -> None:
        self.speed_mps: float = 0.0
        self.distance_m: float = 0.0
        self.wheelie_distance_m: float = 0.0
        self.state: BikeState = BikeState.RIDING
        self.angle_rad: float = 0.0
        self.angular_velocity_rad_s: float = 0.0

    @property
    def speed_kmh(self) -> float:
        """Current speed in kilometres per hour."""
        return self.speed_mps * 3.6

    @property
    def angle_deg(self) -> float:
        """Current front-up pitch angle in degrees."""
        return math.degrees(self.angle_rad)

    def update(
        self,
        dt: float,
        *,
        throttle: bool,
        brake: bool,
        pop_wheelie: bool = False,
    ) -> None:
        """Advance one fixed timestep.

        W accelerates in both modes. During a wheelie it also adds lifting
        torque. S brakes and applies a strong front-down pitch correction.
        SHIFT + W initiates a pop wheelie above the minimum launch speed.
        """
        if not math.isfinite(dt) or dt <= 0.0:
            raise ValueError("dt must be a finite positive number")

        if self.state is BikeState.RIDING:
            self._update_forward_speed(
                dt, throttle=throttle, brake=brake, wheelie=False
            )
            if (
                pop_wheelie
                and throttle
                and not brake
                and self.speed_mps >= physics.MIN_POP_SPEED_MPS
            ):
                self.state = BikeState.WHEELIE
                self.angle_rad = 0.0
                self.angular_velocity_rad_s = (
                    physics.POP_WHEELIE_ANGULAR_VELOCITY
                )

        elif self.state is BikeState.WHEELIE:
            self._update_forward_speed(
                dt, throttle=throttle, brake=brake, wheelie=True
            )
            self._update_wheelie_balance(
                dt, throttle=throttle, brake=brake
            )

    def _update_forward_speed(
        self,
        dt: float,
        *,
        throttle: bool,
        brake: bool,
        wheelie: bool,
    ) -> None:
        """Integrate motor drive, braking, rolling resistance, and air drag."""
        previous_speed = self.speed_mps

        if brake:
            acceleration = -physics.BRAKE_DECELERATION_MPS2
        elif throttle:
            base_acceleration = (
                physics.WHEELIE_ACCELERATION_MPS2
                if wheelie
                else physics.ACCELERATION_MPS2
            )
            speed_ratio = min(previous_speed / physics.MAX_SPEED_MPS, 1.0)
            acceleration = base_acceleration * (1.0 - 0.22 * speed_ratio)
        else:
            acceleration = -(
                physics.ROLLING_RESISTANCE_MPS2
                + physics.AERO_DRAG_MPS2_PER_MPS2 * previous_speed**2
            )

        self.speed_mps = min(
            physics.MAX_SPEED_MPS,
            max(0.0, previous_speed + acceleration * dt),
        )
        self._advance_distance(previous_speed, self.speed_mps, dt)

        if wheelie:
            self.wheelie_distance_m += (
                0.5 * (previous_speed + self.speed_mps) * dt
            )

    def _advance_distance(
        self, previous_speed: float, current_speed: float, dt: float
    ) -> None:
        """Integrate travelled distance from average speed."""
        self.distance_m += 0.5 * (previous_speed + current_speed) * dt

    def _update_wheelie_balance(
        self, dt: float, *, throttle: bool, brake: bool
    ) -> None:
        """Integrate pitch around the rear tyre contact point."""
        gravity_acceleration = (
            -physics.WHEELIE_GRAVITY_ANGULAR_ACCEL
            * math.cos(self.angle_rad)
        )

        if brake:
            control_acceleration = -physics.WHEELIE_BRAKE_ANGULAR_ACCEL
        elif throttle:
            speed_ratio = min(self.speed_mps / physics.MAX_SPEED_MPS, 1.0)
            torque_factor = 1.0 - 0.12 * speed_ratio
            control_acceleration = (
                physics.WHEELIE_THROTTLE_ANGULAR_ACCEL * torque_factor
            )
        else:
            control_acceleration = 0.0

        angular_acceleration = (
            gravity_acceleration
            + control_acceleration
            - physics.WHEELIE_ANGULAR_DAMPING
            * self.angular_velocity_rad_s
        )

        self.angular_velocity_rad_s += angular_acceleration * dt
        self.angle_rad += self.angular_velocity_rad_s * dt

        if self.angle_rad >= physics.MAX_WHEELIE_ANGLE_RAD:
            self.angle_rad = physics.MAX_WHEELIE_ANGLE_RAD
            if self.angular_velocity_rad_s > 0.0:
                self.angular_velocity_rad_s = 0.0

        if (
            self.angle_rad <= physics.WHEELIE_LANDING_ANGLE_RAD
            and self.angular_velocity_rad_s < 0.0
        ):
            self.state = BikeState.RIDING
            self.angle_rad = 0.0
            self.angular_velocity_rad_s = 0.0
