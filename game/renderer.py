"""Sunset seafront scene, wheelie bike, title screen, and ride HUD."""

from __future__ import annotations

import math

import pygame

from config import settings
from game.bike import Bike, BikeState
from game.road import Road


class Renderer:
    """Render a 1280x720 game canvas and scale it to the active display."""

    WIDTH = settings.WINDOW_WIDTH
    HEIGHT = settings.WINDOW_HEIGHT

    RED = (244, 55, 61)
    RED_DARK = (128, 27, 38)
    WHITE = (247, 244, 242)
    MUTED = (190, 185, 190)
    DARK = (16, 13, 23)
    BIKE_BLACK = (18, 19, 25)
    BIKE_METAL = (164, 170, 179)
    BIKE_RED = (226, 35, 44)
    BIKE_RED_LIGHT = (255, 75, 67)
    CYAN = (90, 225, 219)
    GOLD = (246, 198, 76)

    PALETTES = {
        "Sunset Seafront": {
            "sky_top": (41, 15, 26),
            "sky_bottom": (248, 107, 89),
            "sea": (90, 27, 106),
            "island": (104, 35, 91),
            "hills": (49, 28, 54),
        },
        "City Jumps": {
            "sky_top": (24, 19, 42),
            "sky_bottom": (231, 82, 105),
            "sea": (54, 38, 101),
            "island": (88, 42, 105),
            "hills": (40, 29, 66),
        },
        "Holiday Village": {
            "sky_top": (53, 20, 42),
            "sky_bottom": (255, 155, 91),
            "sea": (111, 42, 101),
            "island": (138, 50, 93),
            "hills": (61, 35, 58),
        },
        "Ski Mountain": {
            "sky_top": (37, 57, 91),
            "sky_bottom": (190, 143, 153),
            "sea": (76, 99, 130),
            "island": (101, 108, 139),
            "hills": (50, 70, 91),
        },
    }

    def __init__(self) -> None:
        self.canvas = pygame.Surface((self.WIDTH, self.HEIGHT)).convert()
        self.font_huge = pygame.font.Font(None, 70)
        self.font_title = pygame.font.Font(None, 61)
        self.font_subtitle = pygame.font.Font(None, 48)
        self.font_menu = pygame.font.Font(None, 32)
        self.font_large = pygame.font.Font(None, 42)
        self.font_medium = pygame.font.Font(None, 25)
        self.font_small = pygame.font.Font(None, 19)
        self.font_tiny = pygame.font.Font(None, 16)

    def draw(
        self,
        screen: pygame.Surface,
        bike: Bike,
        road: Road,
        *,
        menu_mode: bool = False,
        location: str = "Sunset Seafront",
        notice: str = "",
        selected_nav: int = 0,
    ) -> None:
        """Draw the shared world and either the title screen or ride HUD."""
        ground_y = road.surface_y(self.HEIGHT)
        palette = self.PALETTES.get(location, self.PALETTES["Sunset Seafront"])

        self._draw_sky_and_water(self.canvas, palette)
        self._draw_coastline(self.canvas, palette)
        self._draw_roads(self.canvas, road, ground_y)
        self._draw_cars(self.canvas, road, ground_y)

        visual_angle = max(bike.angle_rad, 0.88) if menu_mode else bike.angle_rad
        self._draw_bike(
            self.canvas,
            rear_x=720,
            ground_y=ground_y,
            angle_rad=visual_angle,
            distance_m=bike.distance_m,
        )

        if menu_mode:
            self._draw_title_menu(
                self.canvas, bike, location, notice, selected_nav
            )
        else:
            self._draw_ride_hud(self.canvas, bike, location)

        if screen.get_size() == self.canvas.get_size():
            screen.blit(self.canvas, (0, 0))
        else:
            scaled = pygame.transform.smoothscale(self.canvas, screen.get_size())
            screen.blit(scaled, (0, 0))

    def _draw_sky_and_water(
        self,
        screen: pygame.Surface,
        palette: dict[str, tuple[int, int, int]],
    ) -> None:
        sky_top = palette["sky_top"]
        sky_bottom = palette["sky_bottom"]
        horizon = 302

        for band in range(42):
            blend = band / 41
            color = tuple(
                round(a + (b - a) * blend)
                for a, b in zip(sky_top, sky_bottom)
            )
            y0 = round(horizon * band / 42)
            y1 = round(horizon * (band + 1) / 42) + 1
            pygame.draw.rect(
                screen, color, pygame.Rect(0, y0, self.WIDTH, y1 - y0)
            )

        # A soft solar halo, sunset disc, and colored horizon haze.
        halo = pygame.Surface((300, 300), pygame.SRCALPHA)
        for radius, alpha in ((142, 12), (118, 18), (92, 26), (70, 32)):
            pygame.draw.circle(
                halo, (255, 164, 143, alpha), (150, 150), radius
            )
        screen.blit(halo, (790 - 150, 236 - 150))
        pygame.draw.circle(screen, (255, 213, 171), (820, 315), 48)
        pygame.draw.circle(screen, (255, 238, 210), (820, 315), 55, 2)

        sea = palette["sea"]
        pygame.draw.rect(screen, sea, pygame.Rect(0, horizon, self.WIDTH, 143))
        pygame.draw.line(
            screen, (255, 171, 160), (0, horizon), (self.WIDTH, horizon), 3
        )

        # Low islands frame the sun and horizon.
        pygame.draw.polygon(
            screen, palette["island"],
            [
                (0, 333), (55, 326), (106, 339), (170, 326), (225, 340),
                (276, 333), (315, 351), (315, 397), (0, 397),
            ],
        )
        pygame.draw.polygon(
            screen, palette["island"],
            [
                (1015, 347), (1050, 325), (1095, 320), (1136, 334),
                (1170, 326), (1210, 345), (1280, 339), (1280, 409),
                (1015, 409),
            ],
        )

        # Sunset reflection and short, irregular sea glints.
        for index in range(13):
            y = 333 + index * 8
            half = 13 + index * 6
            center = 820 + math.sin(index * 0.8) * 13
            color = (255, 187 - min(index * 5, 55), 164)
            pygame.draw.line(
                screen, color,
                (int(center - half), y), (int(center + half), y),
                2 if index % 3 else 3,
            )
        for row in range(5):
            y = 350 + row * 15
            for col in range(8):
                x = (col * 177 + row * 43) % self.WIDTH
                width = 17 + ((col + row) % 4) * 10
                pygame.draw.line(
                    screen, (139, 72, 137),
                    (x, y), (x + width, y), 1
                )

        # Distant skyline behind the promenade.
        buildings = [
            (315, 348, 28, 42), (348, 339, 35, 51), (389, 352, 24, 38),
            (421, 333, 42, 57), (468, 344, 28, 46), (502, 331, 31, 59),
            (540, 348, 25, 42), (571, 337, 34, 53), (611, 351, 28, 39),
        ]
        for x, y, width, height in buildings:
            pygame.draw.rect(
                screen, (47, 28, 54),
                pygame.Rect(x, y, width, height),
            )
            pygame.draw.rect(
                screen, (69, 39, 68),
                pygame.Rect(x + 4, y + 4, max(2, width - 8), 3),
            )
            for wx in range(x + 7, x + width - 3, 10):
                for wy in range(y + 9, y + height - 4, 12):
                    if (wx + wy) % 3:
                        pygame.draw.rect(
                            screen, (226, 165, 112),
                            pygame.Rect(wx, wy, 3, 5),
                        )

    def _draw_palm(
        self,
        screen: pygame.Surface,
        x: int,
        base_y: int,
        top_y: int,
        scale: float = 1.0,
        lean: int = 0,
    ) -> None:
        top_x = x + lean
        trunk_color = (100, 64, 42)
        pygame.draw.polygon(
            screen, trunk_color,
            [
                (x - int(8 * scale), base_y),
                (x + int(7 * scale), base_y),
                (top_x + int(4 * scale), top_y),
                (top_x - int(2 * scale), top_y),
            ],
        )
        for mark in range(5):
            y = base_y - int((base_y - top_y) * (mark + 1) / 6)
            pygame.draw.line(
                screen, (139, 91, 53),
                (x - 3, y), (x + 5, y - 2), 2
            )

        leaf_color = (19, 77, 54)
        leaf_light = (28, 100, 66)
        fronds = [
            ((-82, -34), (-50, -12), (-7, -7)),
            ((-72, 8), (-39, 22), (-4, 3)),
            ((-42, -67), (-20, -35), (0, -6)),
            ((75, -52), (43, -18), (5, -4)),
            ((91, -8), (49, 12), (5, 2)),
            ((50, 22), (25, 22), (2, 4)),
        ]
        for index, (tip, mid, root) in enumerate(fronds):
            p1 = (top_x + int(root[0] * scale), top_y + int(root[1] * scale))
            p2 = (top_x + int(mid[0] * scale), top_y + int(mid[1] * scale))
            p3 = (top_x + int(tip[0] * scale), top_y + int(tip[1] * scale))
            pygame.draw.lines(
                screen, leaf_color if index % 2 else leaf_light,
                False, [p1, p2, p3], max(2, int(8 * scale))
            )
            pygame.draw.line(
                screen, (42, 119, 72), p2, p3, max(1, int(2 * scale))
            )

    def _draw_coastline(
        self,
        screen: pygame.Surface,
        palette: dict[str, tuple[int, int, int]],
    ) -> None:
        # Beach strip and the stylized seafront wall.
        pygame.draw.rect(
            screen, (191, 145, 105), pygame.Rect(0, 416, self.WIDTH, 43)
        )
        pygame.draw.polygon(
            screen, (225, 195, 164),
            [
                (0, 423), (105, 420), (220, 424), (335, 419),
                (470, 426), (620, 420), (760, 425), (910, 419),
                (1080, 423), (1180, 417), (1280, 421),
                (1280, 478), (0, 478),
            ],
        )
        pygame.draw.lines(
            screen, (64, 191, 182), False,
            [
                (0, 429), (135, 424), (255, 431), (390, 425),
                (525, 433), (675, 425), (815, 431), (960, 424),
                (1100, 430), (1210, 424), (1280, 427),
            ],
            5,
        )
        pygame.draw.line(
            screen, (119, 101, 99), (0, 476), (self.WIDTH, 476), 4
        )
        for x in range(12, self.WIDTH, 118):
            pygame.draw.line(
                screen, (187, 157, 139), (x, 447), (x + 4, 475), 2
            )

        # Small beach kiosks echo the buildings in the reference scene.
        self._draw_kiosk(screen, 465, 385, (117, 55, 49), (129, 63, 54))
        self._draw_kiosk(screen, 665, 389, (20, 132, 130), (15, 94, 103))

        # Promenade lamp and poles.
        pygame.draw.rect(screen, (34, 24, 43), pygame.Rect(606, 269, 9, 201))
        pygame.draw.rect(screen, (34, 24, 43), pygame.Rect(596, 464, 28, 9))
        pygame.draw.lines(
            screen, (34, 24, 43), False,
            [(610, 278), (610, 251), (637, 251), (637, 270)], 8
        )
        pygame.draw.circle(screen, (255, 232, 175), (637, 278), 9)
        pygame.draw.circle(screen, (255, 215, 150), (637, 278), 15, 2)

        self._draw_palm(screen, 268, 448, 169, 1.05, 12)
        self._draw_palm(screen, 1197, 445, 174, 0.98, -12)
        self._draw_palm(screen, 314, 454, 210, 0.73, 7)
        self._draw_palm(screen, 1235, 453, 202, 0.76, -6)

        # Subtle palm shadows on the sand.
        pygame.draw.ellipse(
            screen, (116, 88, 81), pygame.Rect(194, 443, 155, 13)
        )
        pygame.draw.ellipse(
            screen, (116, 88, 81), pygame.Rect(1130, 442, 150, 12)
        )

    def _draw_kiosk(
        self,
        screen: pygame.Surface,
        x: int,
        y: int,
        wall_color: tuple[int, int, int],
        roof_color: tuple[int, int, int],
    ) -> None:
        pygame.draw.rect(
            screen, wall_color, pygame.Rect(x, y, 65, 68)
        )
        pygame.draw.polygon(
            screen, roof_color,
            [(x - 8, y + 4), (x + 31, y - 23), (x + 75, y + 4)],
        )
        pygame.draw.rect(
            screen, (47, 43, 48), pygame.Rect(x + 13, y + 20, 13, 48)
        )
        pygame.draw.rect(
            screen, (181, 190, 174), pygame.Rect(x + 39, y + 16, 13, 22)
        )
        pygame.draw.line(
            screen, (42, 36, 40), (x, y + 68), (x + 65, y + 68), 3
        )

    def _draw_roads(
        self, screen: pygame.Surface, road: Road, ground_y: int
    ) -> None:
        # Sidewalk lip and dark asphalt.
        pygame.draw.rect(
            screen, (183, 166, 157),
            pygame.Rect(0, ground_y - 15, self.WIDTH, 18)
        )
        pygame.draw.line(
            screen, (72, 57, 62),
            (0, ground_y + 3), (self.WIDTH, ground_y + 3), 4
        )
        pygame.draw.rect(
            screen, (24, 22, 32),
            pygame.Rect(0, ground_y + 5, self.WIDTH, self.HEIGHT - ground_y - 5)
        )

        # Road texture and double yellow center lines.
        offset = road.marking_offset_px
        for y in (ground_y + 57, ground_y + 132):
            x = -offset * 0.55
            while x < self.WIDTH:
                pygame.draw.line(
                    screen, (49, 45, 54),
                    (int(x), y), (int(x + 34), y + 1), 2
                )
                x += 87

        for y in (ground_y + 50, ground_y + 62):
            pygame.draw.line(
                screen, (235, 190, 42),
                (0, y), (self.WIDTH, y), 5 if y == ground_y + 50 else 3
            )
        pygame.draw.line(
            screen, (110, 93, 49),
            (0, ground_y + 68), (self.WIDTH, ground_y + 68), 1
        )

    def _draw_car(
        self,
        screen: pygame.Surface,
        x: int,
        y: int,
        width: int,
        color: tuple[int, int, int],
        accent: tuple[int, int, int],
    ) -> None:
        # Side-on low-poly coupe with glass, trim, lamps and visible tyres.
        body = [
            (x + 4, y + 42), (x + 24, y + 17), (x + 85, y + 5),
            (x + width - 92, y + 7), (x + width - 35, y + 32),
            (x + width - 8, y + 42), (x + width, y + 65),
            (x + width - 10, y + 82), (x + 12, y + 82), (x, y + 63),
        ]
        pygame.draw.polygon(screen, color, body)
        pygame.draw.lines(screen, (28, 24, 33), True, body, 3)
        roof = [
            (x + 79, y + 12), (x + 104, y - 18),
            (x + width - 108, y - 16), (x + width - 73, y + 14),
        ]
        pygame.draw.polygon(screen, accent, roof)
        pygame.draw.polygon(
            screen, (37, 36, 51),
            [(x + 111, y + 10), (x + 126, y - 10),
             (x + width // 2 - 5, y - 10), (x + width // 2 - 5, y + 11)],
        )
        pygame.draw.polygon(
            screen, (37, 36, 51),
            [(x + width // 2 + 5, y - 10), (x + width - 116, y - 10),
             (x + width - 88, y + 12), (x + width // 2 + 5, y + 12)],
        )
        pygame.draw.line(
            screen, (91, 77, 91),
            (x + 15, y + 55), (x + width - 8, y + 55), 2
        )
        for wheel_x in (x + 73, x + width - 77):
            pygame.draw.circle(screen, (11, 12, 17), (wheel_x, y + 72), 25)
            pygame.draw.circle(screen, (92, 94, 103), (wheel_x, y + 72), 15)
            pygame.draw.circle(screen, (164, 166, 171), (wheel_x, y + 72), 6)
        pygame.draw.rect(
            screen, (255, 236, 205),
            pygame.Rect(x + width - 18, y + 43, 11, 13), border_radius=3
        )
        pygame.draw.rect(
            screen, (245, 69, 65),
            pygame.Rect(x + 5, y + 45, 9, 12), border_radius=2
        )

    def _draw_cars(
        self, screen: pygame.Surface, road: Road, ground_y: int
    ) -> None:
        shift = int(road.marking_offset_px * 0.22)
        self._draw_car(
            screen, 64 - shift, ground_y - 83, 370,
            (105, 39, 72), (80, 48, 80)
        )
        self._draw_car(
            screen, 797 - shift, ground_y - 70, 280,
            (111, 75, 160), (75, 60, 104)
        )

    @staticmethod
    def _transform_point(
        pivot: tuple[int, int],
        local_point: tuple[float, float],
        angle_rad: float,
    ) -> tuple[int, int]:
        """Rotate +X-forward/+Y-down coordinates around the rear axle."""
        local_x, local_y = local_point
        cosine = math.cos(angle_rad)
        sine = math.sin(angle_rad)
        return (
            round(pivot[0] + local_x * cosine + local_y * sine),
            round(pivot[1] - local_x * sine + local_y * cosine),
        )

    def _draw_bike(
        self,
        screen: pygame.Surface,
        *,
        rear_x: int,
        ground_y: int,
        angle_rad: float,
        distance_m: float,
    ) -> None:
        radius = settings.BIKE_WHEEL_RADIUS
        wheelbase = settings.BIKE_WHEELBASE
        pivot = (rear_x, ground_y - radius - 4)
        rear_hub = (0.0, 0.0)
        front_hub = (float(wheelbase), 0.0)

        shadow = pygame.Surface((410, 48), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (7, 8, 15, 105), shadow.get_rect())
        screen.blit(shadow, (rear_x - 20, ground_y - 15))

        spin = -distance_m * settings.ROAD_PIXELS_PER_METER / max(1, radius)
        self._draw_wheel(screen, pivot, rear_hub, radius, angle_rad, spin)
        self._draw_wheel(screen, pivot, front_hub, radius, angle_rad, spin)

        def p(local: tuple[float, float]) -> tuple[int, int]:
            return self._transform_point(pivot, local, angle_rad)

        def line(
            color: tuple[int, int, int],
            start: tuple[float, float],
            end: tuple[float, float],
            thickness: int,
        ) -> None:
            pygame.draw.line(screen, color, p(start), p(end), thickness)

        def poly(
            color: tuple[int, int, int],
            vertices: list[tuple[float, float]],
        ) -> None:
            pygame.draw.polygon(screen, color, [p(vertex) for vertex in vertices])

        # Rear swingarm, shock, and compact electric chassis.
        line(self.BIKE_BLACK, (0, 0), (86, -31), 14)
        line(self.BIKE_METAL, (52, -26), (79, -108), 7)
        line(self.RED, (58, -30), (82, -104), 4)
        line(self.BIKE_BLACK, (82, -35), (111, -25), 13)
        line(self.GOLD, (84, -37), (111, -25), 4)
        line(self.BIKE_BLACK, (84, -30), (120, -110), 15)
        line(self.BIKE_RED, (120, -110), (190, -116), 13)
        line(self.BIKE_BLACK, (120, -110), (190, -116), 6)
        line(self.BIKE_METAL, (190, -116), front_hub, 10)
        line(self.BIKE_RED, (197, -119), (226, 0), 8)
        line(self.BIKE_BLACK, (207, -119), (235, 0), 5)

        # Motor block and angular battery side panels.
        poly(
            self.BIKE_BLACK,
            [(77, -91), (143, -103), (163, -67),
             (151, -27), (100, -23), (72, -49)],
        )
        poly(
            self.BIKE_RED,
            [(87, -85), (139, -96), (153, -67),
             (143, -38), (104, -34), (83, -55)],
        )
        poly(
            self.BIKE_BLACK,
            [(103, -79), (137, -85), (143, -53), (108, -47)],
        )
        pygame.draw.circle(screen, self.BIKE_METAL, p((120, -62)), 10)
        pygame.draw.circle(screen, self.BIKE_BLACK, p((120, -62)), 5)

        # Rear plastics, seat, upper battery spine, front number plate.
        poly(
            self.BIKE_BLACK,
            [(8, -111), (39, -125), (94, -124),
             (87, -111), (42, -108)],
        )
        poly(
            self.BIKE_RED,
            [(8, -87), (35, -108), (82, -111),
             (65, -98), (29, -93)],
        )
        poly(
            self.BIKE_BLACK,
            [(66, -115), (101, -133), (155, -130),
             (178, -115), (140, -106), (92, -103)],
        )
        poly(
            self.BIKE_RED,
            [(172, -113), (197, -136), (240, -124),
             (249, -113), (206, -118)],
        )
        line(self.BIKE_METAL, (78, -108), (117, -102), 5)
        line(self.BIKE_BLACK, (92, -27), (119, -23), 12)
        pygame.draw.circle(screen, self.BIKE_METAL, p((94, -26)), 8)

        # Handlebar, grips, and brake lever.
        line(self.BIKE_BLACK, (188, -119), (215, -144), 7)
        line(self.BIKE_METAL, (205, -142), (229, -137), 5)
        line(self.BIKE_BLACK, (225, -137), (239, -135), 8)
        line(self.BIKE_METAL, (225, -135), (242, -127), 2)

        # Rider leans back while the bike rotates around the rear contact point.
        hip = (70, -142)
        shoulder = (34, -207)
        helmet = (14, -243)
        elbow = (106, -174)
        hand = (211, -133)
        line(self.BIKE_BLACK, hip, shoulder, 22)
        line(self.WHITE, (48, -185), (39, -201), 6)
        line(self.BIKE_BLACK, shoulder, elbow, 14)
        line(self.BIKE_BLACK, elbow, hand, 12)
        line(self.RED, (111, -171), (157, -151), 5)
        pygame.draw.circle(screen, (222, 214, 200), p(hand), 7)

        # Bent legs and dark boots.
        line(self.BIKE_BLACK, hip, (103, -87), 16)
        line(self.BIKE_BLACK, (103, -87), (133, -66), 13)
        line(self.BIKE_RED, (119, -76), (136, -67), 5)
        line(self.BIKE_BLACK, hip, (44, -91), 14)
        line(self.BIKE_BLACK, (44, -91), (58, -56), 13)
        line(self.BIKE_BLACK, (58, -56), (92, -46), 13)
        line(self.BIKE_METAL, (77, -48), (95, -44), 4)

        # Helmet, visor and highlight strokes.
        helmet_center = p(helmet)
        pygame.draw.circle(screen, self.BIKE_BLACK, helmet_center, 20)
        pygame.draw.circle(screen, self.RED, helmet_center, 18, 4)
        visor_rect = pygame.Rect(0, 0, 28, 8)
        visor_rect.center = (helmet_center[0] + 8, helmet_center[1] + 1)
        pygame.draw.ellipse(screen, self.CYAN, visor_rect)
        pygame.draw.line(
            screen, self.WHITE, p((34, -207)), p((50, -198)), 5
        )

    def _draw_wheel(
        self,
        screen: pygame.Surface,
        pivot: tuple[int, int],
        local_hub: tuple[float, float],
        radius: int,
        angle_rad: float,
        spin: float,
    ) -> None:
        center = self._transform_point(pivot, local_hub, angle_rad)
        pygame.draw.circle(screen, (10, 11, 16), center, radius + 5)
        pygame.draw.circle(screen, (34, 37, 45), center, radius + 1, 5)
        pygame.draw.circle(screen, self.BIKE_METAL, center, radius - 7, 3)
        pygame.draw.circle(screen, (67, 75, 84), center, radius - 12, 2)

        spoke_radius = radius - 13
        for index in range(12):
            spoke_angle = spin + index * math.tau / 12
            local_spoke = (
                local_hub[0] + math.cos(spoke_angle) * spoke_radius,
                local_hub[1] + math.sin(spoke_angle) * spoke_radius,
            )
            endpoint = self._transform_point(pivot, local_spoke, angle_rad)
            pygame.draw.line(screen, (133, 142, 150), center, endpoint, 2)

        pygame.draw.circle(screen, (195, 200, 202), center, 8)
        pygame.draw.circle(screen, (25, 27, 33), center, 4)

        for index in range(18):
            tread_angle = index * math.tau / 18
            inner = (
                local_hub[0] + math.cos(tread_angle) * (radius - 2),
                local_hub[1] + math.sin(tread_angle) * (radius - 2),
            )
            outer = (
                local_hub[0] + math.cos(tread_angle + 0.05) * (radius + 4),
                local_hub[1] + math.sin(tread_angle + 0.05) * (radius + 4),
            )
            pygame.draw.line(
                screen, (72, 76, 84),
                self._transform_point(pivot, inner, angle_rad),
                self._transform_point(pivot, outer, angle_rad),
                3,
            )

    def _draw_title_menu(
        self,
        screen: pygame.Surface,
        bike: Bike,
        location: str,
        notice: str,
        selected_nav: int,
    ) -> None:
        # Soft black left vignette keeps the type readable without hiding scene art.
        shade = pygame.Surface((485, self.HEIGHT), pygame.SRCALPHA)
        for strip in range(48):
            x = strip * 485 // 48
            width = (strip + 1) * 485 // 48 - x
            alpha = max(0, int(218 * (1.0 - strip / 48) ** 1.35))
            pygame.draw.rect(
                shade, (12, 8, 17, alpha),
                pygame.Rect(x, 0, width, self.HEIGHT),
            )
        screen.blit(shade, (0, 0))

        top_icons = pygame.Surface((142, 38), pygame.SRCALPHA)
        pygame.draw.rect(
            top_icons, (11, 11, 17, 150), top_icons.get_rect(), border_radius=16
        )
        screen.blit(top_icons, (12, 10))
        pygame.draw.polygon(
            screen, (226, 226, 230),
            [(27, 21), (36, 18), (34, 30), (25, 28)],
        )
        pygame.draw.line(screen, (226, 226, 230), (66, 19), (80, 19), 2)
        pygame.draw.line(screen, (226, 226, 230), (66, 24), (80, 24), 2)
        pygame.draw.line(screen, (226, 226, 230), (66, 29), (80, 29), 2)
        pygame.draw.rect(
            screen, (226, 226, 230), pygame.Rect(108, 18, 19, 13), 2,
            border_radius=3,
        )
        pygame.draw.line(screen, (226, 226, 230), (113, 31), (109, 35), 2)

        title = self.font_title.render("W  H  E  E  L  I  E", True, self.WHITE)
        screen.blit(title, (62, 70))
        subtitle = self.font_subtitle.render("SYNDICATE", True, self.RED)
        screen.blit(subtitle, (62, 142))
        pygame.draw.rect(screen, self.RED, pygame.Rect(64, 197, 250, 4))

        tagline = self.font_small.render(
            f"Riding the Electric Enduro on {location}",
            True, (218, 210, 207),
        )
        screen.blit(tagline, (65, 214))

        ride = self.font_huge.render("Ride", True, self.WHITE)
        screen.blit(ride, (64, 248))
        enter_rect = pygame.Rect(179, 259, 58, 25)
        pygame.draw.rect(
            screen, (24, 23, 31, 220), enter_rect, border_radius=7
        )
        pygame.draw.rect(
            screen, (122, 115, 128), enter_rect, 1, border_radius=7
        )
        enter = self.font_tiny.render("ENTER", True, self.WHITE)
        screen.blit(enter, enter.get_rect(center=enter_rect.center))

        from game.menu import MainMenu

        for index, item in enumerate(MainMenu.NAV_ITEMS):
            y = 302 + index * 32
            selected = index == selected_nav
            color = self.WHITE if selected else (237, 232, 233)
            font = self.font_menu if selected else self.font_medium
            label = font.render(item, True, color)
            screen.blit(label, (65, y))
            if item == "Challenges":
                pygame.draw.circle(screen, self.RED, (227, y + 12), 10)
                count = self.font_tiny.render("3", True, self.WHITE)
                screen.blit(count, count.get_rect(center=(227, y + 12)))

        self._draw_featured_cards(screen)

        # Location chips and compact live stats along the bottom edge.
        footer = pygame.Surface((self.WIDTH, 112), pygame.SRCALPHA)
        pygame.draw.rect(
            footer, (9, 8, 16, 175), footer.get_rect()
        )
        screen.blit(footer, (0, 608))

        from game.menu import MainMenu

        for index, (name, rect) in enumerate(
            zip(MainMenu.LOCATIONS, MainMenu.LOCATION_RECTS)
        ):
            active = name == location
            fill = (246, 244, 247) if active else (13, 13, 20, 180)
            color = (25, 23, 30) if active else self.WHITE
            if active:
                pygame.draw.rect(screen, fill, rect, border_radius=15)
            else:
                pygame.draw.rect(
                    screen, (12, 12, 19), rect, border_radius=15
                )
                pygame.draw.rect(
                    screen, (198, 190, 202), rect, 1, border_radius=15
                )
            label = self.font_tiny.render(name, True, color)
            screen.blit(label, label.get_rect(center=rect.center))

        pygame.draw.line(
            screen, (84, 76, 91), (64, 644), (506, 644), 1
        )
        stats = [
            ("RIDE DISTANCE", f"{bike.distance_m:,.0f} M", 65, self.CYAN),
            ("REAR WHEEL", f"{bike.wheelie_distance_m:,.1f} M", 205, self.WHITE),
            ("CURRENT SPEED", f"{bike.speed_kmh:,.0f} KM/H", 350, self.WHITE),
            ("LEVEL", "01", 495, self.GOLD),
        ]
        for label, value, x, color in stats:
            small = self.font_tiny.render(label, True, (162, 155, 169))
            large = self.font_medium.render(value, True, color)
            screen.blit(small, (x, 659))
            screen.blit(large, (x, 678))

        if notice:
            msg = self.font_tiny.render(notice, True, (255, 220, 160))
            screen.blit(msg, (660, 681))

    def _draw_featured_cards(self, screen: pygame.Surface) -> None:
        header = self.font_large.render("FEATURED", True, (242, 240, 240))
        screen.blit(header, (934, 25))
        pygame.draw.rect(screen, self.RED, pygame.Rect(936, 64, 66, 3))
        tiny = self.font_tiny.render(
            "PASSES  /  YOURS FOR GOOD", True, (231, 217, 215)
        )
        screen.blit(tiny, (1090, 39))

        cards = [
            ("RACE KIT", "Helmet, suit and bike decals", "R$ 30", (245, 70, 65)),
            ("NEON LIGHTS", "Glow lights for your electric bike", "R$ 20", (58, 225, 157)),
            ("VIP", "Exclusive tag and custom paint", "R$ 249", (188, 91, 255)),
        ]
        for index, (title, description, price, accent) in enumerate(cards):
            y = 82 + index * 94
            rect = pygame.Rect(926, y, 326, 82)
            shadow = pygame.Surface((340, 96), pygame.SRCALPHA)
            pygame.draw.rect(
                shadow, (*accent, 22), pygame.Rect(0, 0, 340, 96),
                border_radius=18,
            )
            screen.blit(shadow, (rect.x - 7, rect.y - 7))
            card_surface = pygame.Surface(rect.size, pygame.SRCALPHA)
            pygame.draw.rect(
                card_surface, (37, 25, 35, 218),
                card_surface.get_rect(), border_radius=17,
            )
            screen.blit(card_surface, rect.topleft)
            pygame.draw.rect(
                screen, accent, rect, 2, border_radius=17
            )
            icon_surface = pygame.Surface((72, 72), pygame.SRCALPHA)
            pygame.draw.circle(icon_surface, (*accent, 55), (36, 36), 34)
            pygame.draw.circle(icon_surface, accent, (36, 36), 29, 2)
            screen.blit(icon_surface, (938, y + 5))
            glyph = ("KIT", "LED", "VIP")[index]
            glyph_surface = self.font_tiny.render(glyph, True, self.WHITE)
            screen.blit(
                glyph_surface, glyph_surface.get_rect(center=(974, y + 41))
            )

            title_surface = self.font_medium.render(title, True, self.WHITE)
            description_surface = self.font_tiny.render(
                description, True, (205, 194, 194)
            )
            screen.blit(title_surface, (1017, y + 13))
            screen.blit(description_surface, (1018, y + 36))

            price_rect = pygame.Rect(1017, y + 54, 82, 23)
            pygame.draw.rect(
                screen, self.RED, price_rect, border_radius=12
            )
            price_surface = self.font_tiny.render(price, True, self.WHITE)
            screen.blit(
                price_surface, price_surface.get_rect(center=price_rect.center)
            )

        all_rect = pygame.Rect(926, 367, 326, 37)
        pygame.draw.rect(
            screen, (21, 17, 27, 220), all_rect, border_radius=18
        )
        pygame.draw.rect(
            screen, (173, 153, 165), all_rect, 1, border_radius=18
        )
        all_text = self.font_tiny.render(
            "SEE ALL 8 PASSES IN THE SHOP  >", True, self.WHITE
        )
        screen.blit(all_text, all_text.get_rect(center=all_rect.center))

    def _draw_ride_hud(
        self,
        screen: pygame.Surface,
        bike: Bike,
        location: str,
    ) -> None:
        panel = pygame.Surface((300, 143), pygame.SRCALPHA)
        pygame.draw.rect(
            panel, (11, 11, 20, 218), panel.get_rect(), border_radius=16
        )
        pygame.draw.rect(
            panel, (242, 55, 65, 170), panel.get_rect(), 2, border_radius=16
        )
        screen.blit(panel, (24, 22))

        label = self.font_tiny.render("WHEELIE SYNDICATE  /  LIVE", True, self.MUTED)
        value = self.font_huge.render(
            f"{bike.speed_kmh:05.1f}", True, self.WHITE
        )
        unit = self.font_small.render("KM/H", True, self.RED)
        mode = self.font_medium.render(
            bike.state.value.upper(), True,
            self.RED if bike.state is BikeState.WHEELIE else self.CYAN,
        )
        angle = self.font_small.render(
            f"PITCH  {bike.angle_deg:04.1f} DEG", True, self.WHITE
        )
        dist = self.font_small.render(
            f"REAR WHEEL  {bike.wheelie_distance_m:06.1f} M",
            True, self.WHITE,
        )
        screen.blit(label, (43, 39))
        screen.blit(value, (40, 55))
        screen.blit(unit, (214, 88))
        screen.blit(mode, (43, 105))
        screen.blit(angle, (155, 109))
        screen.blit(dist, (43, 128))

        location_text = self.font_small.render(
            location.upper(), True, self.WHITE
        )
        location_bg = pygame.Surface(
            (location_text.get_width() + 34, 34), pygame.SRCALPHA
        )
        pygame.draw.rect(
            location_bg, (12, 10, 19, 200),
            location_bg.get_rect(), border_radius=16
        )
        x = self.WIDTH - location_bg.get_width() - 24
        screen.blit(location_bg, (x, 23))
        screen.blit(location_text, (x + 17, 32))

        controls = pygame.Surface((560, 42), pygame.SRCALPHA)
        pygame.draw.rect(
            controls, (9, 9, 16, 208), controls.get_rect(), border_radius=14
        )
        screen.blit(controls, (24, self.HEIGHT - 59))
        help_text = self.font_small.render(
            "W  THROTTLE     S  BRAKE     SHIFT + W  POP WHEELIE     ESC  MENU",
            True, self.WHITE,
        )
        screen.blit(help_text, (43, self.HEIGHT - 46))

        fullscreen = self.font_tiny.render("F11  FULLSCREEN", True, self.WHITE)
        screen.blit(
            fullscreen,
            (self.WIDTH - fullscreen.get_width() - 26, self.HEIGHT - 39),
        )
