"""Application entry point for the Wheelie Game prototype."""

from __future__ import annotations

import pygame

from config import physics, settings
from game.bike import Bike
from game.renderer import Renderer
from game.road import Road


def main() -> None:
    """Run the game with a fixed-step simulation and independent rendering."""
    pygame.init()
    try:
        screen = pygame.display.set_mode(settings.WINDOW_SIZE)
        pygame.display.set_caption(settings.WINDOW_TITLE)

        clock = pygame.time.Clock()
        bike = Bike()
        road = Road()
        renderer = Renderer()

        running = True
        accumulator = 0.0

        while running:
            # Frame time is used only to feed the fixed-step accumulator.
            frame_time = clock.tick(settings.TARGET_FPS) / 1000.0
            accumulator += min(frame_time, physics.MAX_FRAME_TIME)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False

            if not running:
                break

            keys = pygame.key.get_pressed()
            throttle = keys[pygame.K_w]
            brake = keys[pygame.K_s]
            pop_wheelie = (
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
