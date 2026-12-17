"""Motorcycle motion and the first rear-wheel balance model.

This module deliberately has no Pygame dependency so the simulation can be
tested headlessly. Rendering reads the state but never changes it.
"""

from __future__ import annotations

import math
from enum import Enum

from config import physics


class BikeState(str, Enum):
    """High-level riding mode."""

    RIDING = "riding"
    WHEELIE = "wheelie"


class Bike:
    """Lightweight motorcycle model for straight riding and wheelies."""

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
        """Advance the simulation by one fixed timestep.

        In RIDING, W and S control forward speed. In WHEELIE, those same keys
        control pitch: W raises the front and S lowers it. SHIFT + W requests
        a pop wheelie, but it is accepted only above the minimum launch speed.
        """
        if not math.isfinite(dt) or dt <= 0.0:
            raise ValueError("dt must be a finite positive number")

        if self.state is BikeState.RIDING:
            self._update_riding_speed(dt, throttle=throttle, brake=brake)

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
            self._update_wheelie_speed(dt)
            self._update_wheelie_balance(
                dt, throttle=throttle, brake=brake
            )

    def _update_riding_speed(
        self, dt: float, *, throttle: bool, brake: bool
    ) -> None:
        """Update speed on two wheels; braking takes priority over throttle."""
        previous_speed = self.speed_mps

        if brake:
            acceleration = -physics.BRAKE_DECELERATION_MPS2
        elif throttle:
            acceleration = physics.ACCELERATION_MPS2
        else:
            acceleration = -physics.ROLLING_RESISTANCE_MPS2

        self.speed_mps = min(
            physics.MAX_SPEED_MPS,
            max(0.0, previous_speed + acceleration * dt),
        )
        self._advance_distance(previous_speed, self.speed_mps, dt)

    def _update_wheelie_speed(self, dt: float) -> None:
        """Keep forward motion coasting while W/S are dedicated pitch inputs."""
        previous_speed = self.speed_mps
        self.speed_mps = max(
            0.0,
            previous_speed
            - physics.WHEELIE_ROLLING_RESISTANCE_MPS2 * dt,
        )
        self._advance_distance(previous_speed, self.speed_mps, dt)
        self.wheelie_distance_m += (
            0.5 * (previous_speed + self.speed_mps) * dt
        )

    def _advance_distance(
        self, previous_speed: float, current_speed: float, dt: float
    ) -> None:
        """Integrate travelled distance using average speed for this step."""
        self.distance_m += 0.5 * (previous_speed + current_speed) * dt

    def _update_wheelie_balance(
        self, dt: float, *, throttle: bool, brake: bool
    ) -> None:
        """Integrate front-up rotation about the rear tyre contact point.

        Gravity lowers the front wheel. Throttle supplies positive angular
        acceleration; brake supplies a stronger negative input. Angular
        damping keeps the response controllable without an automatic balance
        assist, so the player remains responsible for corrections.
        """
        gravity_acceleration = (
            -physics.WHEELIE_GRAVITY_ANGULAR_ACCEL
            * math.cos(self.angle_rad)
        )

        if brake:
            control_acceleration = -physics.WHEELIE_BRAKE_ANGULAR_ACCEL
        elif throttle:
            control_acceleration = physics.WHEELIE_THROTTLE_ANGULAR_ACCEL
        else:
            control_acceleration = 0.0

        angular_acceleration = (
            gravity_acceleration
            + control_acceleration
            - physics.WHEELIE_ANGULAR_DAMPING
            * self.angular_velocity_rad_s
        )

        # Semi-implicit Euler is stable for this small fixed simulation step.
        self.angular_velocity_rad_s += angular_acceleration * dt
        self.angle_rad += self.angular_velocity_rad_s * dt

        if self.angle_rad >= physics.MAX_WHEELIE_ANGLE_RAD:
            self.angle_rad = physics.MAX_WHEELIE_ANGLE_RAD
            # Stop further upward rotation, but preserve negative velocity so
            # the brake can always bring the front wheel back down.
            if self.angular_velocity_rad_s > 0.0:
                self.angular_velocity_rad_s = 0.0

        if (
            self.angle_rad <= physics.WHEELIE_LANDING_ANGLE_RAD
            and self.angular_velocity_rad_s < 0.0
        ):
            self.state = BikeState.RIDING
            self.angle_rad = 0.0
            self.angular_velocity_rad_s = 0.0
