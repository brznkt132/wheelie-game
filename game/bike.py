"""Electric enduro motion, rider weight transfer, and suspension dynamics."""

from __future__ import annotations

import math
from enum import Enum

from config import physics


class BikeState(str, Enum):
    """High-level riding mode."""

    RIDING = "riding"
    WHEELIE = "wheelie"


class Bike:
    """A parameter-driven electric dirt-bike model with sprung chassis."""

    def __init__(self) -> None:
        self.speed_mps: float = 0.0
        self.acceleration_mps2: float = 0.0
        self.distance_m: float = 0.0
        self.wheelie_distance_m: float = 0.0
        self.wheel_rotation_rad: float = 0.0

        self.state: BikeState = BikeState.RIDING
        self.angle_rad: float = 0.0
        self.angular_velocity_rad_s: float = 0.0

        self.front_suspension_m: float = physics.FRONT_SUSPENSION_SAG_M
        self.rear_suspension_m: float = physics.REAR_SUSPENSION_SAG_M
        self.front_suspension_velocity_mps: float = 0.0
        self.rear_suspension_velocity_mps: float = 0.0

        self.rider_lean_rad: float = 0.0
        self.rider_lean_velocity_rad_s: float = 0.0
        self.rider_crouch: float = 0.16
        self.rider_crouch_velocity: float = 0.0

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
        road_bump_mps2: float = 0.0,
    ) -> None:
        """Advance one fixed timestep, including sprung chassis and rider.

        W accelerates and lifts the front during a wheelie. S brakes and
        applies a front-down pitch correction. Road roughness excites both
        dampers. Rider lean is a separately damped body response.
        """
        if not math.isfinite(dt) or dt <= 0.0:
            raise ValueError("dt must be a finite positive number")
        if not math.isfinite(road_bump_mps2):
            raise ValueError("road_bump_mps2 must be finite")

        previous_state = self.state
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

        # A landing loads both springs sharply, then the dampers settle.
        if previous_state is BikeState.WHEELIE and self.state is BikeState.RIDING:
            self.front_suspension_velocity_mps += 1.05
            self.rear_suspension_velocity_mps += 1.45

        self._update_suspension(dt, road_bump_mps2)
        self._update_rider_lean(dt, throttle=throttle, brake=brake)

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
            drive_acceleration = -physics.BRAKE_DECELERATION_MPS2
        elif throttle:
            base_acceleration = (
                physics.WHEELIE_ACCELERATION_MPS2
                if wheelie
                else physics.ACCELERATION_MPS2
            )
            speed_ratio = min(previous_speed / physics.MAX_SPEED_MPS, 1.0)
            drive_acceleration = base_acceleration * (1.0 - 0.22 * speed_ratio)
        else:
            drive_acceleration = -(
                physics.ROLLING_RESISTANCE_MPS2
                + physics.AERO_DRAG_MPS2_PER_MPS2 * previous_speed**2
            )

        self.speed_mps = min(
            physics.MAX_SPEED_MPS,
            max(0.0, previous_speed + drive_acceleration * dt),
        )
        self.acceleration_mps2 = (self.speed_mps - previous_speed) / dt

        travelled = 0.5 * (previous_speed + self.speed_mps) * dt
        self.distance_m += travelled
        self.wheel_rotation_rad += travelled / physics.WHEEL_RADIUS_M

        if wheelie:
            self.wheelie_distance_m += travelled

    def _update_wheelie_balance(
        self,
        dt: float,
        *,
        throttle: bool,
        brake: bool,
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

    def _update_suspension(self, dt: float, road_bump_mps2: float) -> None:
        """Solve front and rear spring/damper motion independently.

        Acceleration transfers load toward the rear; braking transfers it to
        the fork. A small road input excites the springs continuously.
        """
        acceleration = max(-physics.BRAKE_DECELERATION_MPS2,
                           min(self.acceleration_mps2, physics.ACCELERATION_MPS2))
        front_target = (
            physics.FRONT_SUSPENSION_SAG_M
            + max(0.0, -acceleration) * 0.0050
            - max(0.0, acceleration) * 0.0018
            + road_bump_mps2 * 0.006
        )
        rear_target = (
            physics.REAR_SUSPENSION_SAG_M
            + max(0.0, acceleration) * 0.0044
            - max(0.0, -acceleration) * 0.0018
            + road_bump_mps2 * 0.007
        )

        if self.state is BikeState.WHEELIE:
            front_target -= 0.026
            rear_target += 0.012

        front_target = max(
            0.018,
            min(physics.FRONT_SUSPENSION_MAX_TRAVEL_M, front_target),
        )
        rear_target = max(
            0.018,
            min(physics.REAR_SUSPENSION_MAX_TRAVEL_M, rear_target),
        )

        bump_force = road_bump_mps2 * physics.SUSPENSION_BUMP_FORCE
        front_accel = (
            (front_target - self.front_suspension_m)
            * physics.FRONT_SUSPENSION_STIFFNESS
            - self.front_suspension_velocity_mps
            * physics.FRONT_SUSPENSION_DAMPING
            + bump_force
        )
        rear_accel = (
            (rear_target - self.rear_suspension_m)
            * physics.REAR_SUSPENSION_STIFFNESS
            - self.rear_suspension_velocity_mps
            * physics.REAR_SUSPENSION_DAMPING
            + bump_force * 1.12
        )

        self.front_suspension_velocity_mps += front_accel * dt
        self.rear_suspension_velocity_mps += rear_accel * dt
        self.front_suspension_m += self.front_suspension_velocity_mps * dt
        self.rear_suspension_m += self.rear_suspension_velocity_mps * dt

        if self.front_suspension_m <= 0.008:
            self.front_suspension_m = 0.008
            self.front_suspension_velocity_mps = max(
                0.0, self.front_suspension_velocity_mps
            )
        elif self.front_suspension_m >= physics.FRONT_SUSPENSION_MAX_TRAVEL_M:
            self.front_suspension_m = physics.FRONT_SUSPENSION_MAX_TRAVEL_M
            self.front_suspension_velocity_mps = min(
                0.0, self.front_suspension_velocity_mps
            )

        if self.rear_suspension_m <= 0.008:
            self.rear_suspension_m = 0.008
            self.rear_suspension_velocity_mps = max(
                0.0, self.rear_suspension_velocity_mps
            )
        elif self.rear_suspension_m >= physics.REAR_SUSPENSION_MAX_TRAVEL_M:
            self.rear_suspension_m = physics.REAR_SUSPENSION_MAX_TRAVEL_M
            self.rear_suspension_velocity_mps = min(
                0.0, self.rear_suspension_velocity_mps
            )

    def _update_rider_lean(
        self,
        dt: float,
        *,
        throttle: bool,
        brake: bool,
    ) -> None:
        """Move the rider's upper body against chassis acceleration."""
        del throttle  # Acceleration already contains the motor/load response.
        acceleration_ratio = max(
            -1.0,
            min(self.acceleration_mps2 / 12.0, 1.0),
        )
        target = -acceleration_ratio * 0.30
        if self.state is BikeState.WHEELIE:
            target -= 0.13
        if brake:
            target += 0.11
        target = max(
            -physics.RIDER_MAX_LEAN_RAD,
            min(physics.RIDER_MAX_LEAN_RAD, target),
        )

        lean_acceleration = (
            (target - self.rider_lean_rad)
            * physics.RIDER_LEAN_STIFFNESS
            - self.rider_lean_velocity_rad_s
            * physics.RIDER_LEAN_DAMPING
        )
        self.rider_lean_velocity_rad_s += lean_acceleration * dt
        self.rider_lean_rad += self.rider_lean_velocity_rad_s * dt
        self.rider_lean_rad = max(
            -physics.RIDER_MAX_LEAN_RAD,
            min(physics.RIDER_MAX_LEAN_RAD, self.rider_lean_rad),
        )

        # A second spring controls knee/hip flex. Speed tucks the rider in;
        # braking and wheelie landings make the rider absorb more movement.
        target_crouch = 0.12 + min(self.speed_mps / physics.MAX_SPEED_MPS, 1.0) * 0.08
        if self.state is BikeState.WHEELIE:
            target_crouch += 0.18
        if brake:
            target_crouch += 0.12
        if abs(self.acceleration_mps2) > 7.0:
            target_crouch += 0.05
        target_crouch = max(0.08, min(0.52, target_crouch))
        crouch_acceleration = (
            (target_crouch - self.rider_crouch) * 24.0
            - self.rider_crouch_velocity * 9.0
        )
        self.rider_crouch_velocity += crouch_acceleration * dt
        self.rider_crouch += self.rider_crouch_velocity * dt
        self.rider_crouch = max(0.05, min(0.58, self.rider_crouch))
