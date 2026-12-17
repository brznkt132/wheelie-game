"""Flat road model and scrolling presentation offset."""

from __future__ import annotations

from dataclasses import dataclass

from config import settings


@dataclass(slots=True)
class Road:
    """A flat road whose markings scroll as the motorcycle travels."""

    marking_offset_px: float = 0.0

    def update(self, distance_delta_m: float) -> None:
        """Advance the road markings by the distance travelled this step."""
        if distance_delta_m < 0.0:
            raise ValueError("distance_delta_m cannot be negative")

        self.marking_offset_px = (
            self.marking_offset_px
            + distance_delta_m * settings.ROAD_PIXELS_PER_METER
        ) % settings.ROAD_MARKING_SPACING

    def surface_y(self, screen_height: int) -> int:
        """Return the flat road surface height for the current viewport."""
        return int(screen_height * settings.ROAD_HORIZON_RATIO)
