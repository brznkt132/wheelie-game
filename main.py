"""Application entry point for the Surron-style Wheelie Session."""

from __future__ import annotations

import pygame

from config import physics, settings
from game.bike import Bike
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


def main() -> None:
    """Run fixed-step physics with independent, scalable rendering."""
    pygame.init()
    try:
        pygame.display.set_caption(settings.WINDOW_TITLE)
        fullscreen = settings.START_FULLSCREEN
        screen = create_display(fullscreen)

        clock = pygame.time.Clock()
        bike = Bike()
        road = Road()
        renderer = Renderer()

        running = True
        accumulator = 0.0

        while running:
            frame_time = clock.tick(settings.TARGET_FPS) / 1000.0
            accumulator += min(frame_time, physics.MAX_FRAME_TIME)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_F11 or (
                        event.key == pygame.K_RETURN
                        and event.mod & pygame.KMOD_ALT
                    ):
                        fullscreen = not fullscreen
                        screen = create_display(fullscreen)

            if not running:
                break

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
                )
                road.update(bike.distance_m - previous_distance)
                accumulator -= physics.FIXED_DT

            renderer.draw(screen, bike, road)
            pygame.display.flip()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
