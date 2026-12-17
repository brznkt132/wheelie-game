"""Pure Pygame presentation for the first prototype."""

from __future__ import annotations

import pygame

from config import settings
from game.bike import Bike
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
        self._draw_bike(screen, width, ground_y)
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

        # Double centre marking, matching the simple side-on reference.
        line_y = ground_y + 58
        pygame.draw.line(
            screen, self.ROAD_LINE, (0, line_y), (width, line_y), 4
        )
        pygame.draw.line(
            screen, self.ROAD_LINE, (0, line_y + 12), (width, line_y + 12), 3
        )

        # A lower dashed marking provides a subtle sense of forward travel.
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

    def _draw_bike(
        self, screen: pygame.Surface, width: int, ground_y: int
    ) -> None:
        radius = settings.BIKE_WHEEL_RADIUS
        rear_x = int(width * 0.37)
        front_x = rear_x + settings.BIKE_WHEELBASE
        wheel_y = ground_y - radius - 3

        self._draw_wheel(screen, rear_x, wheel_y, radius)
        self._draw_wheel(screen, front_x, wheel_y, radius)

        rear_hub = (rear_x, wheel_y)
        front_hub = (front_x, wheel_y)
        crank = (rear_x + 91, wheel_y - 18)
        seat_post = (rear_x + 58, wheel_y - 70)
        seat_end = (rear_x + 24, wheel_y - 76)
        head_tube = (front_x - 17, wheel_y - 88)
        handlebar = (front_x + 15, wheel_y - 104)

        # Main frame and engine.
        pygame.draw.line(screen, self.BIKE_FRAME, rear_hub, crank, 9)
        pygame.draw.line(screen, self.BIKE_FRAME, crank, head_tube, 9)
        pygame.draw.line(screen, self.BIKE_FRAME, head_tube, rear_hub, 8)
        pygame.draw.line(screen, self.BIKE_DETAIL, crank, seat_post, 7)
        pygame.draw.line(screen, self.BIKE_FRAME, seat_post, seat_end, 10)
        pygame.draw.line(screen, self.BIKE_FRAME, head_tube, front_hub, 8)
        pygame.draw.line(screen, self.BIKE_DETAIL, head_tube, handlebar, 6)
        pygame.draw.line(
            screen,
            (34, 35, 38),
            (crank[0] - 18, crank[1] - 10),
            (crank[0] + 20, crank[1] + 15),
            18,
        )
        pygame.draw.circle(screen, (115, 116, 113), crank, 10)

        # Rider silhouette: upright torso, arms to the bars, legs to the pegs.
        hip = (rear_x + 82, wheel_y - 111)
        shoulder = (rear_x + 115, wheel_y - 190)
        helmet = (shoulder[0] + 13, shoulder[1] - 28)
        hand = handlebar

        pygame.draw.line(screen, self.RIDER, hip, shoulder, 17)
        pygame.draw.line(
            screen, self.RIDER, shoulder, (hand[0] - 8, hand[1] + 3), 9
        )
        pygame.draw.line(
            screen,
            self.RIDER,
            hip,
            (rear_x + 110, wheel_y - 43),
            11,
        )
        pygame.draw.line(
            screen,
            self.RIDER,
            (rear_x + 110, wheel_y - 43),
            (rear_x + 128, wheel_y - 40),
            8,
        )
        pygame.draw.circle(screen, self.RIDER, helmet, 18)
        pygame.draw.arc(
            screen,
            self.RIDER_ACCENT,
            pygame.Rect(helmet[0] - 17, helmet[1] - 18, 34, 34),
            3.7,
            6.0,
            4,
        )
        pygame.draw.line(
            screen,
            self.RIDER_ACCENT,
            (shoulder[0] - 5, shoulder[1] + 15),
            (shoulder[0] + 17, shoulder[1] + 15),
            5,
        )

    def _draw_wheel(
        self,
        screen: pygame.Surface,
        center_x: int,
        center_y: int,
        radius: int,
    ) -> None:
        center = (center_x, center_y)
        pygame.draw.circle(screen, self.TIRE, center, radius + 3)
        pygame.draw.circle(screen, self.RIM, center, radius - 7, 4)
        pygame.draw.circle(screen, (91, 95, 96), center, 5)
        for spoke_x, spoke_y in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            endpoint = (
                center_x + spoke_x * (radius - 10),
                center_y + spoke_y * (radius - 10),
            )
            pygame.draw.line(screen, (122, 126, 126), center, endpoint, 2)

    def _draw_hud(self, screen: pygame.Surface, bike: Bike) -> None:
        panel = pygame.Surface((260, 100), pygame.SRCALPHA)
        panel.fill((*self.PANEL, 205))
        screen.blit(panel, (28, 26))

        label = self.font_small.render("SPEED", True, (193, 194, 187))
        value = self.font_large.render(
            f"{bike.speed_kmh:05.1f}", True, self.TEXT
        )
        unit = self.font_small.render("KM/H", True, self.TEXT)
        screen.blit(label, (44, 38))
        screen.blit(value, (42, 55))
        screen.blit(unit, (193, 68))

        hint = self.font_medium.render(
            "W  ACCELERATE     S  BRAKE", True, self.TEXT
        )
        screen.blit(hint, (28, screen.get_height() - 42))
