"""Stylized electric enduro rendering for the Wheelie Session."""

from __future__ import annotations

import math

import pygame

from config import settings
from game.bike import Bike, BikeState
from game.road import Road


class Renderer:
    """Draw a polished scene on a 1280x720 reference canvas."""

    WIDTH = settings.WINDOW_WIDTH
    HEIGHT = settings.WINDOW_HEIGHT

    SKY_TOP = (42, 75, 96)
    SKY_BOTTOM = (224, 153, 94)
    SUN = (255, 207, 135)
    DISTANT_HILL = (94, 103, 91)
    MID_HILL = (71, 79, 68)
    FOREGROUND = (48, 57, 48)
    DIRT = (91, 67, 48)
    DIRT_DARK = (62, 49, 40)
    YELLOW = (222, 239, 37)
    YELLOW_DARK = (151, 174, 18)
    BLACK = (17, 21, 24)
    FRAME = (34, 39, 42)
    METAL = (164, 177, 174)
    WHITE = (239, 243, 231)
    MUTED = (167, 180, 176)
    CYAN = (90, 224, 213)

    def __init__(self) -> None:
        self.canvas = pygame.Surface((self.WIDTH, self.HEIGHT)).convert()
        self.font_huge = pygame.font.Font(None, 66)
        self.font_large = pygame.font.Font(None, 43)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 21)
        self.font_tiny = pygame.font.Font(None, 17)

    def draw(self, screen: pygame.Surface, bike: Bike, road: Road) -> None:
        """Render the scene, scaling the reference canvas to the display."""
        width, height = self.canvas.get_size()
        ground_y = road.surface_y(height)
        self._draw_background(self.canvas, width, ground_y)
        self._draw_track(self.canvas, road, width, height, ground_y)
        self._draw_bike(
            self.canvas, width, ground_y, bike.angle_rad, bike.distance_m
        )
        self._draw_hud(self.canvas, bike)

        if screen.get_size() == self.canvas.get_size():
            screen.blit(self.canvas, (0, 0))
        else:
            scaled = pygame.transform.smoothscale(self.canvas, screen.get_size())
            screen.blit(scaled, (0, 0))

    def _draw_background(
        self, screen: pygame.Surface, width: int, ground_y: int
    ) -> None:
        bands = 48
        for index in range(bands):
            blend = index / max(1, bands - 1)
            color = tuple(
                round(top + (bottom - top) * blend)
                for top, bottom in zip(self.SKY_TOP, self.SKY_BOTTOM)
            )
            y0 = int(ground_y * index / bands)
            y1 = int(ground_y * (index + 1) / bands) + 1
            pygame.draw.rect(screen, color, pygame.Rect(0, y0, width, y1 - y0))

        pygame.draw.circle(screen, self.SUN, (1000, 190), 58)
        pygame.draw.circle(screen, (255, 220, 164), (1000, 190), 72, 2)

        pygame.draw.polygon(
            screen, self.DISTANT_HILL,
            [
                (0, ground_y - 88), (115, ground_y - 150),
                (230, ground_y - 94), (380, ground_y - 166),
                (540, ground_y - 93), (690, ground_y - 145),
                (855, ground_y - 83), (1030, ground_y - 143),
                (1170, ground_y - 91), (width, ground_y - 132),
                (width, ground_y), (0, ground_y),
            ],
        )
        pygame.draw.polygon(
            screen, self.MID_HILL,
            [
                (0, ground_y - 47), (150, ground_y - 88),
                (320, ground_y - 43), (500, ground_y - 92),
                (690, ground_y - 38), (875, ground_y - 79),
                (1050, ground_y - 42), (width, ground_y - 70),
                (width, ground_y), (0, ground_y),
            ],
        )
        pygame.draw.rect(
            screen, self.FOREGROUND,
            pygame.Rect(0, ground_y - 8, width, 18),
        )

        for x, y, scale in (
            (75, ground_y - 16, 1.0), (185, ground_y - 23, 0.8),
            (835, ground_y - 18, 0.9), (1110, ground_y - 24, 1.1),
            (1210, ground_y - 15, 0.7),
        ):
            pygame.draw.line(
                screen, (39, 49, 40),
                (x, int(y - 28 * scale)), (x, y + 10), 4
            )
            pygame.draw.polygon(
                screen, (39, 52, 42),
                [
                    (x, int(y - 43 * scale)),
                    (int(x - 17 * scale), int(y - 5 * scale)),
                    (int(x + 17 * scale), int(y - 5 * scale)),
                ],
            )

    def _draw_track(
        self, screen: pygame.Surface, road: Road, width: int,
        height: int, ground_y: int,
    ) -> None:
        pygame.draw.rect(
            screen, self.DIRT,
            pygame.Rect(0, ground_y, width, height - ground_y),
        )
        pygame.draw.line(
            screen, (157, 112, 69),
            (0, ground_y + 3), (width, ground_y + 3), 5
        )
        pygame.draw.line(
            screen, self.DIRT_DARK,
            (0, ground_y + 35), (width, ground_y + 35), 2
        )

        offset = road.marking_offset_px
        for row, color, thickness, shift in (
            (0.28, (108, 78, 54), 3, 0.0),
            (0.54, (74, 57, 44), 4, 0.35),
            (0.78, (126, 91, 59), 2, 0.7),
        ):
            y = ground_y + int((height - ground_y) * row)
            pygame.draw.line(screen, color, (0, y), (width, y), thickness)
            x = -offset * (0.45 + shift)
            while x < width:
                pygame.draw.line(
                    screen, (143, 105, 69),
                    (int(x), y + 16), (int(x + 24), y + 18), 2
                )
                x += 74

        x = -offset
        while x < width:
            pygame.draw.line(
                screen, (187, 145, 94),
                (int(x), ground_y + 118),
                (int(x + settings.ROAD_MARKING_LENGTH), ground_y + 118),
                3,
            )
            x += settings.ROAD_MARKING_SPACING

    @staticmethod
    def _transform_point(
        pivot: tuple[int, int],
        local_point: tuple[float, float],
        angle_rad: float,
    ) -> tuple[int, int]:
        """Rotate local +X-forward/+Y-down coordinates around the rear axle."""
        local_x, local_y = local_point
        cosine = math.cos(angle_rad)
        sine = math.sin(angle_rad)
        return (
            round(pivot[0] + local_x * cosine + local_y * sine),
            round(pivot[1] - local_x * sine + local_y * cosine),
        )

    def _draw_bike(
        self, screen: pygame.Surface, width: int, ground_y: int,
        angle_rad: float, distance_m: float,
    ) -> None:
        radius = settings.BIKE_WHEEL_RADIUS
        wheelbase = settings.BIKE_WHEELBASE
        rear_x = int(width * 0.36)
        rear_y = ground_y - radius - 4
        pivot = (rear_x, rear_y)

        shadow = pygame.Surface((350, 48), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (10, 13, 14, 86), shadow.get_rect())
        screen.blit(shadow, (rear_x - 8, ground_y - 18))

        rear_hub = (0.0, 0.0)
        front_hub = (float(wheelbase), 0.0)
        spin = -distance_m * settings.ROAD_PIXELS_PER_METER / max(1, radius)
        self._draw_wheel(screen, pivot, rear_hub, radius, angle_rad, spin)
        self._draw_wheel(screen, pivot, front_hub, radius, angle_rad, spin)

        def point(local: tuple[float, float]) -> tuple[int, int]:
            return self._transform_point(pivot, local, angle_rad)

        def line(
            color: tuple[int, int, int],
            start: tuple[float, float],
            end: tuple[float, float],
            thickness: int,
        ) -> None:
            pygame.draw.line(screen, color, point(start), point(end), thickness)

        def polygon(
            color: tuple[int, int, int],
            vertices: list[tuple[float, float]],
        ) -> None:
            pygame.draw.polygon(screen, color, [point(p) for p in vertices])

        # Swingarm, main frame, rear shock, and fork.
        line(self.FRAME, rear_hub, (86.0, -30.0), 13)
        line(self.METAL, (52.0, -26.0), (78.0, -104.0), 7)
        line(self.YELLOW_DARK, (58.0, -30.0), (80.0, -100.0), 4)
        line(self.FRAME, (82.0, -37.0), (109.0, -24.0), 13)
        line(self.YELLOW, (83.0, -37.0), (109.0, -24.0), 4)
        line(self.FRAME, (86.0, -30.0), (119.0, -100.0), 14)
        line(self.YELLOW, (119.0, -100.0), (190.0, -111.0), 12)
        line(self.FRAME, (119.0, -100.0), (190.0, -111.0), 7)
        line(self.METAL, (190.0, -111.0), front_hub, 9)
        line(self.YELLOW, (199.0, -117.0), (226.0, 0.0), 7)
        line(self.FRAME, (207.0, -118.0), (234.0, 0.0), 5)

        # Electric motor and sculpted battery housing.
        polygon(
            self.BLACK,
            [
                (78.0, -89.0), (142.0, -101.0), (160.0, -64.0),
                (150.0, -25.0), (99.0, -22.0), (73.0, -48.0),
            ],
        )
        polygon(
            self.YELLOW,
            [
                (88.0, -83.0), (139.0, -92.0), (151.0, -64.0),
                (141.0, -36.0), (104.0, -33.0), (84.0, -53.0),
            ],
        )
        polygon(
            self.BLACK,
            [(103.0, -78.0), (137.0, -83.0), (142.0, -51.0), (108.0, -46.0)],
        )
        pygame.draw.circle(screen, self.METAL, point((119.0, -60.0)), 10)
        pygame.draw.circle(screen, self.BLACK, point((119.0, -60.0)), 5)

        # Battery spine, seat, and bodywork.
        polygon(
            self.FRAME,
            [(69.0, -111.0), (105.0, -125.0), (154.0, -123.0),
             (174.0, -112.0), (139.0, -104.0), (91.0, -101.0)],
        )
        polygon(
            self.YELLOW,
            [(8.0, -84.0), (36.0, -104.0), (82.0, -107.0),
             (65.0, -96.0), (31.0, -92.0)],
        )
        polygon(
            self.YELLOW,
            [(174.0, -111.0), (199.0, -129.0), (239.0, -119.0),
             (246.0, -109.0), (207.0, -116.0)],
        )
        polygon(
            self.BLACK,
            [(15.0, -111.0), (51.0, -121.0), (92.0, -119.0),
             (84.0, -109.0), (43.0, -108.0)],
        )
        line(self.METAL, (78.0, -107.0), (114.0, -100.0), 5)
        line(self.BLACK, (92.0, -26.0), (119.0, -22.0), 12)
        pygame.draw.circle(screen, self.METAL, point((93.0, -25.0)), 8)

        # Rider in dark kit with a bright helmet and gloves.
        hip = (102.0, -132.0)
        shoulder = (129.0, -201.0)
        helmet = (166.0, -238.0)
        hand = (204.0, -128.0)
        elbow = (166.0, -166.0)
        line(self.BLACK, hip, shoulder, 21)
        line(self.WHITE, (119.0, -172.0), (137.0, -195.0), 6)
        line(self.BLACK, shoulder, elbow, 13)
        line(self.BLACK, elbow, hand, 11)
        line(self.YELLOW, elbow, (188.0, -144.0), 5)
        pygame.draw.circle(screen, self.WHITE, point(hand), 7)
        line(self.BLACK, hip, (127.0, -78.0), 15)
        line(self.BLACK, (127.0, -78.0), (164.0, -89.0), 13)
        line(self.YELLOW, (148.0, -87.0), (169.0, -88.0), 5)
        line(self.BLACK, hip, (70.0, -79.0), 13)
        line(self.BLACK, (70.0, -79.0), (56.0, -52.0), 13)
        line(self.BLACK, (56.0, -52.0), (91.0, -43.0), 13)

        helmet_center = point(helmet)
        pygame.draw.circle(screen, self.BLACK, helmet_center, 20)
        pygame.draw.circle(screen, self.YELLOW, helmet_center, 17, 4)
        visor_rect = pygame.Rect(0, 0, 27, 8)
        visor_rect.center = (helmet_center[0] + 8, helmet_center[1] + 1)
        pygame.draw.ellipse(screen, self.CYAN, visor_rect)
        pygame.draw.line(
            screen, self.WHITE,
            point((128.0, -195.0)), point((143.0, -187.0)), 5
        )

        polygon(
            self.YELLOW,
            [(180.0, -129.0), (204.0, -136.0), (211.0, -126.0),
             (190.0, -119.0)],
        )
        plate_center = point((196.0, -128.0))
        plate_text = self.font_tiny.render("E", True, self.BLACK)
        screen.blit(plate_text, plate_text.get_rect(center=plate_center))

    def _draw_wheel(
        self, screen: pygame.Surface, pivot: tuple[int, int],
        local_hub: tuple[float, float], radius: int,
        angle_rad: float, spin: float,
    ) -> None:
        center = self._transform_point(pivot, local_hub, angle_rad)
        pygame.draw.circle(screen, (9, 12, 14), center, radius + 5)
        pygame.draw.circle(screen, (31, 37, 39), center, radius + 1, 5)
        pygame.draw.circle(screen, (145, 158, 158), center, radius - 7, 3)
        pygame.draw.circle(screen, (64, 74, 75), center, radius - 12, 2)

        spoke_radius = radius - 13
        for index in range(10):
            spoke_angle = spin + index * math.tau / 10
            spoke_x = math.cos(spoke_angle) * spoke_radius
            spoke_y = math.sin(spoke_angle) * spoke_radius
            endpoint = self._transform_point(
                pivot,
                (local_hub[0] + spoke_x, local_hub[1] + spoke_y),
                angle_rad,
            )
            pygame.draw.line(screen, (119, 133, 134), center, endpoint, 2)

        pygame.draw.circle(screen, (187, 197, 190), center, 8)
        pygame.draw.circle(screen, self.BLACK, center, 4)

        for index in range(16):
            tread_angle = index * math.tau / 16
            inner = (
                local_hub[0] + math.cos(tread_angle) * (radius - 2),
                local_hub[1] + math.sin(tread_angle) * (radius - 2),
            )
            outer = (
                local_hub[0] + math.cos(tread_angle + 0.045) * (radius + 4),
                local_hub[1] + math.sin(tread_angle + 0.045) * (radius + 4),
            )
            pygame.draw.line(
                screen, (64, 70, 70),
                self._transform_point(pivot, inner, angle_rad),
                self._transform_point(pivot, outer, angle_rad),
                3,
            )

    def _draw_hud(self, screen: pygame.Surface, bike: Bike) -> None:
        panel = pygame.Surface((360, 178), pygame.SRCALPHA)
        pygame.draw.rect(
            panel, (9, 15, 18, 224), panel.get_rect(), border_radius=18
        )
        pygame.draw.rect(
            panel, (222, 239, 37, 185), panel.get_rect(), 2, border_radius=18
        )
        screen.blit(panel, (26, 24))

        brand = self.font_tiny.render(
            "ELECTRIC ENDURO  /  RIDE DATA", True, self.MUTED
        )
        screen.blit(brand, (46, 42))

        speed_label = self.font_small.render("SPEED", True, self.MUTED)
        speed_value = self.font_huge.render(
            f"{bike.speed_kmh:05.1f}", True, self.WHITE
        )
        unit = self.font_small.render("KM/H", True, self.YELLOW)
        screen.blit(speed_label, (46, 64))
        screen.blit(speed_value, (42, 82))
        screen.blit(unit, (228, 119))

        mode_color = self.YELLOW if bike.state is BikeState.WHEELIE else self.CYAN
        pygame.draw.rect(
            screen, mode_color, pygame.Rect(46, 145, 104, 24), border_radius=12
        )
        mode = self.font_tiny.render(bike.state.value.upper(), True, self.BLACK)
        screen.blit(mode, mode.get_rect(center=(98, 157)))

        angle = self.font_small.render(
            f"{bike.angle_deg:04.1f}°", True, self.WHITE
        )
        angle_label = self.font_tiny.render("PITCH", True, self.MUTED)
        screen.blit(angle_label, (166, 146))
        screen.blit(angle, (166, 157))

        distance_label = self.font_tiny.render(
            "WHEELIE DISTANCE", True, self.MUTED
        )
        distance_value = self.font_medium.render(
            f"{bike.wheelie_distance_m:06.1f} M", True, self.YELLOW
        )
        screen.blit(distance_label, (270, 42))
        screen.blit(distance_value, (270, 61))

        controls = pygame.Surface((760, 42), pygame.SRCALPHA)
        pygame.draw.rect(
            controls, (9, 15, 18, 205), controls.get_rect(), border_radius=13
        )
        screen.blit(controls, (26, self.HEIGHT - 61))
        help_text = self.font_small.render(
            "W  THROTTLE     S  BRAKE     SHIFT + W  POP WHEELIE     F11  FULLSCREEN",
            True, self.WHITE,
        )
        screen.blit(help_text, (43, self.HEIGHT - 49))

        tag = self.font_tiny.render(
            "SURRON-STYLE ELECTRIC DIRT BIKE  //  PROTOTYPE",
            True, (196, 205, 190),
        )
        screen.blit(tag, (self.WIDTH - tag.get_width() - 28, 31))
