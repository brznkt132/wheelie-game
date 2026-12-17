"""Articulated side-view motocross rider with independently bending limbs."""

from __future__ import annotations

import math

import pygame


def _joint(
    start: tuple[float, float],
    end: tuple[float, float],
    upper_length: float,
    lower_length: float,
    bend: float,
) -> tuple[float, float]:
    """Solve a two-bone joint for a 2D limb using the cosine rule."""
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    distance = max(0.001, math.hypot(dx, dy))
    max_reach = upper_length + lower_length - 0.001
    min_reach = abs(upper_length - lower_length) + 0.001
    distance = max(min_reach, min(max_reach, distance))
    ux, uy = dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)

    along = (
        upper_length * upper_length
        - lower_length * lower_length
        + distance * distance
    ) / (2.0 * distance)
    height = math.sqrt(
        max(0.0, upper_length * upper_length - along * along)
    )
    base = (start[0] + ux * along, start[1] + uy * along)
    perpendicular = (-uy, ux)
    return (
        base[0] + perpendicular[0] * height * bend,
        base[1] + perpendicular[1] * height * bend,
    )


def draw_articulated_rider(
    surface: pygame.Surface,
    *,
    lean_rad: float,
    crouch: float,
    scale: int = 2,
) -> None:
    """Draw a helmeted rider whose elbows, knees, torso and boots articulate.

    Coordinates are in the 600x450 bike-photo space. The caller rotates the
    finished bike/rider assembly around the rear axle after this pass.
    """
    s = scale
    hip = (242.0, 137.0)
    lean = max(-0.5, min(0.5, -lean_rad))
    crouch = max(0.0, min(1.0, crouch))

    def torso_point(
        point: tuple[float, float],
    ) -> tuple[float, float]:
        dx = point[0] - hip[0]
        dy = point[1] - hip[1] + crouch * 12.0
        cosine = math.cos(lean)
        sine = math.sin(lean)
        return (
            hip[0] + cosine * dx + sine * dy,
            hip[1] - sine * dx + cosine * dy,
        )

    def px(point: tuple[float, float]) -> tuple[int, int]:
        return round(point[0] * s), round(point[1] * s)

    def bone(
        a: tuple[float, float],
        b: tuple[float, float],
        width: int,
        color: tuple[int, int, int],
        highlight: tuple[int, int, int] | None = None,
    ) -> None:
        p1, p2 = px(a), px(b)
        w = width * s
        pygame.draw.line(surface, (12, 14, 19), p1, p2, w + 5 * s)
        pygame.draw.line(surface, color, p1, p2, w)
        if highlight is not None:
            offset = max(1, s)
            pygame.draw.line(
                surface, highlight,
                (p1[0] - offset, p1[1] - offset),
                (p2[0] - offset, p2[1] - offset),
                max(1, s),
            )

    def joint_dot(
        point: tuple[float, float],
        radius: int,
        color: tuple[int, int, int],
    ) -> None:
        pygame.draw.circle(surface, (10, 12, 17), px(point), (radius + 2) * s)
        pygame.draw.circle(surface, color, px(point), radius * s)

    # Body pivots and contact points: grips and foot pegs remain attached to bike.
    shoulder = torso_point((259.0, 78.0))
    neck = torso_point((270.0, 61.0))
    head = torso_point((279.0, 43.0))
    hip_front = torso_point((247.0, 139.0))
    hip_rear = torso_point((231.0, 141.0))

    left_hand = (374.0, 73.0)
    right_hand = (382.0, 78.0)
    foot_front = (294.0, 257.0)
    foot_rear = (258.0, 251.0)

    # Arms use a two-link solution, so elbows flex as the torso moves.
    elbow_back = _joint(shoulder, right_hand, 66.0, 70.0, 1.0)
    elbow_front = _joint(
        (shoulder[0] + 4.0, shoulder[1] + 3.0),
        left_hand,
        66.0,
        70.0,
        1.0,
    )

    # Knees are solved independently between the hip and the fixed foot pegs.
    knee_front = _joint(
        hip_front,
        foot_front,
        75.0 - crouch * 5.0,
        78.0 - crouch * 5.0,
        1.0,
    )
    knee_rear = _joint(
        hip_rear,
        foot_rear,
        70.0 - crouch * 4.0,
        75.0 - crouch * 4.0,
        -1.0,
    )

    suit = (48, 53, 63)
    suit_light = (79, 87, 100)
    red = (213, 37, 47)
    off_white = (217, 220, 218)
    boot = (22, 24, 30)
    glove = (20, 22, 27)

    # Far-side limbs are darker and slightly offset for visual depth.
    bone((shoulder[0] - 4, shoulder[1] + 4),
         (elbow_back[0] - 3, elbow_back[1] + 4), 9, (37, 41, 50))
    bone((elbow_back[0] - 3, elbow_back[1] + 4),
         (right_hand[0] - 2, right_hand[1] + 4), 8, (37, 41, 50))
    bone((hip_rear[0] - 2, hip_rear[1]),
         (knee_rear[0] - 3, knee_rear[1] + 2), 14, (39, 43, 52))
    bone((knee_rear[0] - 3, knee_rear[1] + 2),
         (foot_rear[0] - 2, foot_rear[1]), 11, boot)

    # Near-side arm, glove and front leg.
    bone(shoulder, elbow_front, 12, suit, suit_light)
    bone(elbow_front, left_hand, 9, suit, suit_light)
    bone(hip_front, knee_front, 17, suit, suit_light)
    bone(knee_front, foot_front, 12, suit)
    bone((foot_front[0] - 4, foot_front[1]),
         (foot_front[0] + 18, foot_front[1] + 1), 13, boot)
    bone((foot_rear[0] - 5, foot_rear[1]),
         (foot_rear[0] + 16, foot_rear[1] + 2), 12, boot)

    # Flexible torso shell follows the shoulder pivot, not the bike frame.
    torso = [
        torso_point((250.0, 88.0)),
        torso_point((264.0, 83.0)),
        torso_point((274.0, 110.0)),
        torso_point((260.0, 145.0)),
        torso_point((235.0, 145.0)),
        torso_point((230.0, 119.0)),
    ]
    pygame.draw.polygon(surface, (12, 14, 19), [px(p) for p in torso])
    inner = [
        torso_point((253.0, 91.0)),
        torso_point((262.0, 88.0)),
        torso_point((269.0, 111.0)),
        torso_point((258.0, 137.0)),
        torso_point((240.0, 137.0)),
        torso_point((237.0, 118.0)),
    ]
    pygame.draw.polygon(surface, suit, [px(p) for p in inner])
    stripe = [torso_point((257.0, 95.0)), torso_point((263.0, 99.0)),
              torso_point((252.0, 128.0)), torso_point((246.0, 126.0))]
    pygame.draw.polygon(surface, red, [px(p) for p in stripe])
    pygame.draw.line(
        surface, off_white,
        px(torso_point((251.0, 97.0))),
        px(torso_point((260.0, 102.0))),
        2 * s,
    )

    # Reinforced elbow and knee pads, plus movable joint caps.
    joint_dot(elbow_front, 8, (35, 40, 49))
    joint_dot(knee_front, 9, (29, 33, 41))
    joint_dot(knee_rear, 8, (29, 33, 41))
    joint_dot(shoulder, 7, suit_light)
    joint_dot(hip_front, 7, (52, 57, 67))

    # Red gloves sit over the grips; wrists remain separate from forearms.
    bone(left_hand, (382.0, 70.0), 7, glove)
    bone(right_hand, (390.0, 77.0), 7, glove)
    pygame.draw.circle(surface, red, px(left_hand), 5 * s)
    pygame.draw.circle(surface, red, px(right_hand), 5 * s)

    # Helmet with a hard shell, peak and dark visor.
    helmet_center = px(head)
    pygame.draw.ellipse(
        surface, (9, 11, 16),
        pygame.Rect(
            helmet_center[0] - 19 * s,
            helmet_center[1] - 17 * s,
            39 * s,
            35 * s,
        ),
    )
    pygame.draw.arc(
        surface, off_white,
        pygame.Rect(
            helmet_center[0] - 16 * s,
            helmet_center[1] - 14 * s,
            32 * s,
            28 * s,
        ),
        2.9, 5.9, 2 * s,
    )
    pygame.draw.polygon(
        surface, red,
        [
            px((head[0] - 16, head[1] - 7)),
            px((head[0] + 13, head[1] - 10)),
            px((head[0] + 23, head[1] - 3)),
            px((head[0] + 4, head[1] + 2)),
        ],
    )
    visor = pygame.Rect(
        helmet_center[0] + 3 * s,
        helmet_center[1] - 2 * s,
        19 * s,
        7 * s,
    )
    pygame.draw.ellipse(surface, (48, 91, 111), visor)
    pygame.draw.ellipse(surface, (138, 205, 215), visor, max(1, s))

    # The neck gaiter bridges helmet and the rotating torso.
    bone(neck, shoulder, 8, suit, suit_light)
