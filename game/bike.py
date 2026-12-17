"""Basic straight-line motorcycle motion.

The wheelie balance model will be introduced in a later development stage.
This module deliberately has no Pygame dependency so it can be tested headlessly.
"""

from __future__ import annotations

import math

from config import physics


class Bike:
    """Minimal motorcycle state for the first runnable prototype."""

    def __init__(self) -> None:
        self.speed_mps: float = 0.0
        self.distance_m: float = 0.0

    @property
    def speed_kmh(self) -> float:
        """Current speed in kilometres per hour."""
        return self.speed_mps * 3.6

    def update(self, dt: float, *, throttle: bool, brake: bool) -> None:
        """Advance straight-line motion by one fixed simulation step.

        Braking takes priority when both controls are held. Distance uses the
        average of the old and new speeds to preserve stopping distance when
        the motorcycle reaches zero speed during a step.
        """
        if not math.isfinite(dt) or dt <= 0.0:
            raise ValueError("dt must be a finite positive number")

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
        self.distance_m += 0.5 * (previous_speed + self.speed_mps) * dt
