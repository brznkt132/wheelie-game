"""Extract independently animated vehicle parts from the supplied Stark Varg photo."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame
from PIL import Image, ImageChops, ImageDraw

from config.paths import asset_path


@dataclass(frozen=True, slots=True)
class SpriteLayer:
    """A cropped high-quality surface and its offset in the source blueprint."""

    surface: pygame.Surface
    offset: tuple[int, int]
    source_size: tuple[int, int]


class BikeAssets:
    """Build a reusable layered bike rig from one transparent reference image.

    The source is split once at startup. Wheel assemblies, fork sections and
    flexible fenders are then independently positioned and animated at runtime.
    """

    SUPERSAMPLE = 2

    def __init__(self, path: Path | None = None) -> None:
        source_path = path or asset_path("sprites", "stark_varg_reference.webp")
        if not source_path.exists():
            raise FileNotFoundError(
                f"Bike reference image not found: {source_path}"
            )

        try:
            self.source = Image.open(source_path).convert("RGBA")
        except Exception as exc:
            raise RuntimeError(
                f"Could not load bike reference image {source_path}: {exc}"
            ) from exc

        self.width, self.height = self.source.size
        self.layers = self._extract_layers()

    @staticmethod
    def _polygon_mask(
        size: tuple[int, int],
        points: list[tuple[int, int]],
        antialias: int = 4,
    ) -> Image.Image:
        width, height = size
        mask = Image.new("L", (width * antialias, height * antialias), 0)
        draw = ImageDraw.Draw(mask)
        draw.polygon(
            [
                (x * antialias, y * antialias)
                for x, y in points
            ],
            fill=255,
        )
        return mask.resize(size, Image.Resampling.LANCZOS)

    @staticmethod
    def _circle_mask(
        size: tuple[int, int],
        center: tuple[int, int],
        radius: int,
        antialias: int = 4,
    ) -> Image.Image:
        width, height = size
        mask = Image.new("L", (width * antialias, height * antialias), 0)
        draw = ImageDraw.Draw(mask)
        cx, cy = center
        draw.ellipse(
            (
                (cx - radius) * antialias,
                (cy - radius) * antialias,
                (cx + radius) * antialias,
                (cy + radius) * antialias,
            ),
            fill=255,
        )
        return mask.resize(size, Image.Resampling.LANCZOS)

    @staticmethod
    def _without(
        base: Image.Image,
        removed: Image.Image,
    ) -> Image.Image:
        return ImageChops.multiply(base, ImageChops.invert(removed))

    @staticmethod
    def _union(masks: list[Image.Image]) -> Image.Image:
        result = Image.new("L", masks[0].size, 0)
        for mask in masks:
            result = ImageChops.lighter(result, mask)
        return result

    def _make_layer(self, mask: Image.Image) -> SpriteLayer:
        layer = self.source.copy()
        layer.putalpha(ImageChops.multiply(self.source.getchannel("A"), mask))
        bbox = layer.getchannel("A").getbbox()
        if bbox is None:
            raise ValueError("A bike component mask produced an empty layer")

        left, top, right, bottom = bbox
        pad = 3
        left = max(0, left - pad)
        top = max(0, top - pad)
        right = min(self.width, right + pad)
        bottom = min(self.height, bottom + pad)

        cropped = layer.crop((left, top, right, bottom))
        raw_surface = pygame.image.fromstring(
            cropped.tobytes(), cropped.size, "RGBA"
        )
        factor = self.SUPERSAMPLE
        high_res = pygame.transform.smoothscale(
            raw_surface,
            (cropped.width * factor, cropped.height * factor),
        )
        return SpriteLayer(
            surface=high_res,
            offset=(left, top),
            source_size=cropped.size,
        )

    def _extract_layers(self) -> dict[str, SpriteLayer]:
        size = (self.width, self.height)

        # The wheel circles are separated from the swingarm and fork silhouettes.
        rear_circle = self._circle_mask(size, (83, 302), 87)
        front_circle = self._circle_mask(size, (502, 302), 91)

        swingarm_mask = self._polygon_mask(
            size,
            [
                (105, 264), (135, 258), (380, 238), (413, 245),
                (426, 261), (402, 284), (135, 323), (108, 311), (96, 293),
            ],
        )
        fork_upper = self._polygon_mask(
            size,
            [
                (347, 49), (365, 42), (388, 57), (407, 93),
                (424, 128), (442, 164), (430, 179), (414, 151),
                (395, 118), (376, 84), (359, 63),
            ],
        )
        fork_lower = self._polygon_mask(
            size,
            [
                (409, 148), (428, 160), (445, 189), (460, 226),
                (478, 267), (491, 299), (471, 315), (453, 286),
                (437, 247), (423, 211), (408, 179), (401, 163),
            ],
        )
        front_fender = self._polygon_mask(
            size,
            [
                (425, 125), (448, 127), (487, 130), (526, 137),
                (559, 151), (569, 159), (557, 165), (526, 156),
                (499, 151), (465, 147), (443, 142), (431, 137),
            ],
        )
        rear_fender = self._polygon_mask(
            size,
            [
                (9, 122), (48, 123), (102, 128), (144, 132),
                (181, 140), (211, 154), (226, 170), (216, 193),
                (199, 217), (180, 242), (156, 236), (126, 214),
                (91, 184), (54, 157), (14, 139),
            ],
        )

        rear_wheel_keep = self._without(rear_circle, swingarm_mask)
        front_wheel_keep = self._without(front_circle, fork_lower)
        lower_fork_keep = self._without(fork_lower, front_fender)

        body_removed = self._union(
            [
                rear_wheel_keep,
                front_wheel_keep,
                fork_upper,
                fork_lower,
                front_fender,
                rear_fender,
            ]
        )
        body_keep = ImageChops.invert(body_removed)

        return {
            "body": self._make_layer(body_keep),
            "rear_wheel": self._make_layer(rear_wheel_keep),
            "front_wheel": self._make_layer(front_wheel_keep),
            "fork_upper": self._make_layer(fork_upper),
            "fork_lower": self._make_layer(lower_fork_keep),
            "front_fender": self._make_layer(front_fender),
            "rear_fender": self._make_layer(rear_fender),
        }

    def __getitem__(self, name: str) -> SpriteLayer:
        try:
            return self.layers[name]
        except KeyError as exc:
            raise KeyError(f"Unknown bike component: {name}") from exc
