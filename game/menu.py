"""Main-menu state and mouse/keyboard interaction."""

from __future__ import annotations

import pygame


class MainMenu:
    """Small menu controller for the title screen."""

    LOCATIONS = (
        "Sunset Seafront",
        "City Jumps",
        "Holiday Village",
        "Ski Mountain",
    )
    NAV_ITEMS = (
        "Rideout",
        "Map",
        "Servers",
        "Garage",
        "Challenges",
        "Shop",
        "Donate",
        "Settings",
    )
    LOCATION_RECTS = (
        pygame.Rect(64, 606, 108, 27),
        pygame.Rect(178, 606, 96, 27),
        pygame.Rect(280, 606, 112, 27),
        pygame.Rect(398, 606, 108, 27),
    )

    def __init__(self) -> None:
        self.location_index = 0
        self.selected_nav = 0
        self.notice = ""

    @property
    def location(self) -> str:
        """Currently selected riding environment."""
        return self.LOCATIONS[self.location_index]

    def handle_event(
        self,
        event: pygame.event.Event,
        logical_pos: tuple[int, int] | None = None,
    ) -> str | None:
        """Handle one event; return 'ride' or 'quit' for state transitions."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "quit"
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.selected_nav == 0:
                    return "ride"
                item = self.NAV_ITEMS[self.selected_nav]
                self.notice = f"{item.upper()}  /  FEATURE IN DEVELOPMENT"
                return None
            if event.key == pygame.K_UP:
                self.selected_nav = (self.selected_nav - 1) % len(self.NAV_ITEMS)
            elif event.key == pygame.K_DOWN:
                self.selected_nav = (self.selected_nav + 1) % len(self.NAV_ITEMS)
            elif pygame.K_1 <= event.key <= pygame.K_4:
                self.location_index = event.key - pygame.K_1
            return None

        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return None
        if logical_pos is None:
            return None

        x, y = logical_pos
        if pygame.Rect(60, 244, 245, 50).collidepoint(x, y):
            return "ride"

        for index, rect in enumerate(self.LOCATION_RECTS):
            if rect.collidepoint(x, y):
                self.location_index = index
                self.notice = f"LOCATION SELECTED  /  {self.location.upper()}"
                return None

        for index in range(len(self.NAV_ITEMS)):
            rect = pygame.Rect(60, 298 + index * 33, 250, 32)
            if rect.collidepoint(x, y):
                self.selected_nav = index
                item = self.NAV_ITEMS[index]
                if index == 0:
                    return "ride"
                self.notice = f"{item.upper()}  /  FEATURE IN DEVELOPMENT"
                return None

        return None
