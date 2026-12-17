"""Application entry point for Wheelie Syndicate."""

from __future__ import annotations

import pygame

from config import physics, settings
from game.bike import Bike, BikeState
from game.menu import MainMenu
from game.renderer import Renderer
from game.road import Road


def create_display(fullscreen: bool) -> pygame.Surface:
    """Create the requested display mode and update the mouse cursor."""
    if fullscreen:
        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        screen = pygame.display.set_mode(settings.WINDOW_SIZE)
    pygame.mouse.set_visible(not fullscreen)
    return screen


def to_logical_position(
    position: tuple[int, int], screen: pygame.Surface
) -> tuple[int, int]:
    """Convert physical display coordinates to the 1280x720 UI canvas."""
    width, height = screen.get_size()
    return (
        round(position[0] * settings.LOGICAL_WIDTH / max(1, width)),
        round(position[1] * settings.LOGICAL_HEIGHT / max(1, height)),
    )


def main() -> None:
    """Run the menu and fixed-step riding simulation."""
    pygame.init()
    try:
        pygame.display.set_caption(settings.WINDOW_TITLE)
        fullscreen = settings.START_FULLSCREEN
        screen = create_display(fullscreen)

        clock = pygame.time.Clock()
        bike = Bike()
        road = Road()
        menu = MainMenu()
        renderer = Renderer()

        running = True
        menu_mode = True
        accumulator = 0.0

        while running:
            frame_time = clock.tick(settings.TARGET_FPS) / 1000.0
            accumulator += min(frame_time, physics.MAX_FRAME_TIME)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    continue

                if event.type == pygame.KEYDOWN and (
                    event.key == pygame.K_F11
                    or (
                        event.key == pygame.K_RETURN
                        and event.mod & pygame.KMOD_ALT
                    )
                ):
                    fullscreen = not fullscreen
                    screen = create_display(fullscreen)
                    continue

                if menu_mode:
                    logical_pos = None
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        logical_pos = to_logical_position(event.pos, screen)
                    action = menu.handle_event(event, logical_pos)
                    if action == "ride":
                        menu_mode = False
                        bike.state = BikeState.RIDING
                        bike.angle_rad = 0.0
                        bike.angular_velocity_rad_s = 0.0
                        accumulator = 0.0
                    elif action == "quit":
                        running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    menu_mode = True
                    bike.state = BikeState.RIDING
                    bike.angle_rad = 0.0
                    bike.angular_velocity_rad_s = 0.0
                    accumulator = 0.0

            if not running:
                break

            if not menu_mode:
                keys = pygame.key.get_pressed()
                throttle = bool(keys[pygame.K_w])
                brake = bool(keys[pygame.K_s])
                pop_wheelie = bool(
                    keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
                )

                while accumulator >= physics.FIXED_DT:
                    previous_distance = bike.distance_m
                    bike.update(
                        physics.FIXED_DT,
                        throttle=throttle,
                        brake=brake,
                        pop_wheelie=pop_wheelie,
                        road_bump_mps2=road.bump_acceleration_mps2,
                    )
                    road.update(bike.distance_m - previous_distance)
                    accumulator -= physics.FIXED_DT
            else:
                accumulator = 0.0

            renderer.draw(
                screen,
                bike,
                road,
                menu_mode=menu_mode,
                location=menu.location,
                notice=menu.notice,
                selected_nav=menu.selected_nav,
            )
            pygame.display.flip()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
