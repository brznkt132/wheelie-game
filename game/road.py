"""Scrolling road state and gentle procedural suspension excitation."""

from __future__ import annotations

import math
from dataclasses import dataclass

from config import settings


@dataclass(slots=True)
class Road:
    """A road whose markings and subtle surface undulations scroll by."""

    marking_offset_px: float = 0.0
    distance_m: float = 0.0

    def update(self, distance_delta_m: float) -> None:
        """Advance road distance and scrolling markings."""
        if distance_delta_m < 0.0:
            raise ValueError("distance_delta_m cannot be negative")

        self.distance_m += distance_delta_m
        self.marking_offset_px = (
            self.marking_offset_px
            + distance_delta_m * settings.ROAD_PIXELS_PER_METER
        ) % settings.ROAD_MARKING_SPACING

    @property
    def bump_acceleration_mps2(self) -> float:
        """Return a low-amplitude rolling surface input for the suspension."""
        return (
            math.sin(self.distance_m * 2.15)
            * math.sin(self.distance_m * 0.61)
            * 1.15
        )

    def surface_y(self, screen_height: int) -> int:
        """Return the flat road surface height for the current viewport."""
        return int(screen_height * settings.ROAD_HORIZON_RATIO)
