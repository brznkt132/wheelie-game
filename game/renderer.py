"""Pygame presentation for the first wheelie prototype."""

from __future__ import annotations

import math

import pygame

from config import settings
from game.bike import Bike, BikeState
from game.road import Road


class Renderer:
    """Draw the scene without changing simulation state."""

    SKY = (211, 151, 105)
    SUN = (239, 190, 126)
    FAR_GROUND = (112, 91, 77)
    ROAD_COLOR = (39, 40, 43)
    ROAD_EDGE = (82, 81, 77)
    ROAD_LINE = (224, 185, 87)
    TIRE = (18, 19, 21)
    RIM = (177, 180, 177)
    BIKE_FRAME = (190, 48, 42)
    BIKE_DETAIL = (225, 225, 216)
    RIDER = (30, 32, 35)
    RIDER_ACCENT = (225, 225, 218)
    TEXT = (247, 241, 229)
    PANEL = (25, 27, 30)
    GREEN = (181, 207, 151)

    def __init__(self) -> None:
        self.font_large = pygame.font.Font(None, 40)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 22)

    def draw(self, screen: pygame.Surface, bike: Bike, road: Road) -> None:
        """Render one complete frame."""
        width, height = screen.get_size()
        ground_y = road.surface_y(height)

        screen.fill(self.SKY)
        self._draw_background(screen, width, ground_y)
        self._draw_road(screen, road, width, height, ground_y)
        self._draw_bike(screen, width, ground_y, bike.angle_rad)
        self._draw_hud(screen, bike)

    def _draw_background(
        self, screen: pygame.Surface, width: int, ground_y: int
    ) -> None:
        pygame.draw.circle(
            screen, self.SUN, (int(width * 0.78), int(ground_y * 0.38)), 48
        )
        pygame.draw.rect(
            screen,
            self.FAR_GROUND,
            pygame.Rect(0, ground_y - 15, width, 15),
        )
        pygame.draw.line(
            screen, (147, 111, 87), (0, ground_y - 16), (width, ground_y - 16), 2
        )

    def _draw_road(
        self,
        screen: pygame.Surface,
        road: Road,
        width: int,
        height: int,
        ground_y: int,
    ) -> None:
        pygame.draw.rect(
            screen,
            self.ROAD_COLOR,
            pygame.Rect(0, ground_y, width, height - ground_y),
        )
        pygame.draw.line(
            screen, self.ROAD_EDGE, (0, ground_y), (width, ground_y), 4
        )

        line_y = ground_y + 58
        pygame.draw.line(
            screen, self.ROAD_LINE, (0, line_y), (width, line_y), 4
        )
        pygame.draw.line(
            screen, self.ROAD_LINE, (0, line_y + 12), (width, line_y + 12), 3
        )

        spacing = settings.ROAD_MARKING_SPACING
        offset = road.marking_offset_px
        x = -offset
        dash_y = ground_y + int((height - ground_y) * 0.72)
        while x < width:
            pygame.draw.line(
                screen,
                (151, 151, 146),
                (int(x), dash_y),
                (int(x + settings.ROAD_MARKING_LENGTH), dash_y),
                3,
            )
            x += spacing

    @staticmethod
    def _transform_point(
        pivot: tuple[int, int],
        local_point: tuple[float, float],
        angle_rad: float,
    ) -> tuple[int, int]:
        """Rotate a point about the rear axle; positive angle lifts the front.

        Local coordinates use +X forward and +Y down, matching screen space.
        """
        local_x, local_y = local_point
        cosine = math.cos(angle_rad)
        sine = math.sin(angle_rad)
        screen_x = pivot[0] + local_x * cosine + local_y * sine
        screen_y = pivot[1] - local_x * sine + local_y * cosine
        return round(screen_x), round(screen_y)

    def _draw_bike(
        self,
        screen: pygame.Surface,
        width: int,
        ground_y: int,
        angle_rad: float,
    ) -> None:
        radius = settings.BIKE_WHEEL_RADIUS
        wheelbase = settings.BIKE_WHEELBASE
        rear_x = int(width * 0.37)
        rear_y = ground_y - radius - 3
        pivot = (rear_x, rear_y)

        rear_hub = (0.0, 0.0)
        front_hub = (float(wheelbase), 0.0)
        self._draw_wheel(screen, pivot, rear_hub, radius, angle_rad)
        self._draw_wheel(screen, pivot, front_hub, radius, angle_rad)

        crank = (91.0, -18.0)
        seat_post = (58.0, -70.0)
        seat_end = (24.0, -76.0)
        head_tube = (float(wheelbase - 17), -88.0)
        handlebar = (float(wheelbase + 15), -104.0)

        def point(local: tuple[float, float]) -> tuple[int, int]:
            return self._transform_point(pivot, local, angle_rad)

        # Main frame, swingarm, fork, engine, and handlebars.
        pygame.draw.line(
            screen, self.BIKE_FRAME, point(rear_hub), point(crank), 9
        )
        pygame.draw.line(
            screen, self.BIKE_FRAME, point(crank), point(head_tube), 9
        )
        pygame.draw.line(
            screen, self.BIKE_FRAME, point(head_tube), point(rear_hub), 8
        )
        pygame.draw.line(
            screen, self.BIKE_DETAIL, point(crank), point(seat_post), 7
        )
        pygame.draw.line(
            screen, self.BIKE_FRAME, point(seat_post), point(seat_end), 10
        )
        pygame.draw.line(
            screen, self.BIKE_FRAME, point(head_tube), point(front_hub), 8
        )
        pygame.draw.line(
            screen, self.BIKE_DETAIL, point(head_tube), point(handlebar), 6
        )
        pygame.draw.line(
            screen,
            (34, 35, 38),
            point((crank[0] - 18.0, crank[1] - 10.0)),
            point((crank[0] + 20.0, crank[1] + 15.0)),
            18,
        )
        pygame.draw.circle(screen, (115, 116, 113), point(crank), 10)

        # Rider is part of the same assembly and rotates with the motorcycle.
        hip = (82.0, -111.0)
        shoulder = (115.0, -190.0)
        helmet = (128.0, -218.0)
        hand = handlebar

        pygame.draw.line(screen, self.RIDER, point(hip), point(shoulder), 17)
        pygame.draw.line(
            screen,
            self.RIDER,
            point(shoulder),
            point((hand[0] - 8.0, hand[1] + 3.0)),
            9,
        )
        pygame.draw.line(
            screen,
            self.RIDER,
            point(hip),
            point((110.0, -43.0)),
            11,
        )
        pygame.draw.line(
            screen,
            self.RIDER,
            point((110.0, -43.0)),
            point((128.0, -40.0)),
            8,
        )

        helmet_center = point(helmet)
        pygame.draw.circle(screen, self.RIDER, helmet_center, 18)
        helmet_rect = pygame.Rect(0, 0, 34, 34)
        helmet_rect.center = helmet_center
        pygame.draw.arc(
            screen, self.RIDER_ACCENT, helmet_rect, 3.7, 6.0, 4
        )
        pygame.draw.line(
            screen,
            self.RIDER_ACCENT,
            point((110.0, -175.0)),
            point((132.0, -175.0)),
            5,
        )

    def _draw_wheel(
        self,
        screen: pygame.Surface,
        pivot: tuple[int, int],
        local_hub: tuple[float, float],
        radius: int,
        angle_rad: float,
    ) -> None:
        center = self._transform_point(pivot, local_hub, angle_rad)
        pygame.draw.circle(screen, self.TIRE, center, radius + 3)
        pygame.draw.circle(screen, self.RIM, center, radius - 7, 4)
        pygame.draw.circle(screen, (91, 95, 96), center, 5)

        spoke_radius = radius - 10
        for spoke_x, spoke_y in (
            (0.0, -spoke_radius),
            (float(spoke_radius), 0.0),
            (0.0, float(spoke_radius)),
            (-float(spoke_radius), 0.0),
        ):
            endpoint = self._transform_point(
                pivot,
                (local_hub[0] + spoke_x, local_hub[1] + spoke_y),
                angle_rad,
            )
            pygame.draw.line(screen, (122, 126, 126), center, endpoint, 2)

    def _draw_hud(self, screen: pygame.Surface, bike: Bike) -> None:
        panel = pygame.Surface((340, 158), pygame.SRCALPHA)
        panel.fill((*self.PANEL, 210))
        screen.blit(panel, (28, 26))

        label = self.font_small.render("SPEED", True, (193, 194, 187))
        value = self.font_large.render(
            f"{bike.speed_kmh:05.1f}", True, self.TEXT
        )
        unit = self.font_small.render("KM/H", True, self.TEXT)
        screen.blit(label, (44, 38))
        screen.blit(value, (42, 55))
        screen.blit(unit, (193, 68))

        mode_text = bike.state.value.upper()
        mode_color = self.GREEN if bike.state is BikeState.WHEELIE else self.TEXT
        mode = self.font_medium.render(mode_text, True, mode_color)
        angle = self.font_small.render(
            f"ANGLE  {bike.angle_deg:04.1f} DEG", True, self.TEXT
        )
        screen.blit(mode, (44, 100))
        screen.blit(angle, (160, 105))

        distance_label = self.font_small.render(
            "REAR-WHEEL DIST.", True, (193, 194, 187)
        )
        distance_value = self.font_medium.render(
            f"{bike.wheelie_distance_m:06.1f} M", True, self.TEXT
        )
        screen.blit(distance_label, (44, 132))
        screen.blit(distance_value, (230, 128))

        if bike.state is BikeState.WHEELIE:
            hint_text = "W  LIFT       S  LOWER"
        else:
            hint_text = "W  ACCELERATE     SHIFT + W  POP"
        hint = self.font_medium.render(hint_text, True, self.TEXT)
        screen.blit(hint, (28, screen.get_height() - 42))
