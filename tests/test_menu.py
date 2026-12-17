"""Tests for title-screen input and location selection."""

from types import SimpleNamespace

import pygame

from game.menu import MainMenu


def test_enter_starts_the_ride() -> None:
    menu = MainMenu()
    event = SimpleNamespace(type=pygame.KEYDOWN, key=pygame.K_RETURN)
    assert menu.handle_event(event) == "ride"


def test_escape_quits_from_the_title_screen() -> None:
    menu = MainMenu()
    event = SimpleNamespace(type=pygame.KEYDOWN, key=pygame.K_ESCAPE)
    assert menu.handle_event(event) == "quit"


def test_keyboard_shortcut_selects_a_location() -> None:
    menu = MainMenu()
    event = SimpleNamespace(type=pygame.KEYDOWN, key=pygame.K_3)
    assert menu.handle_event(event) is None
    assert menu.location == "Holiday Village"


def test_clicking_a_location_chip_changes_the_scene() -> None:
    menu = MainMenu()
    event = SimpleNamespace(
        type=pygame.MOUSEBUTTONDOWN,
        button=1,
    )
    assert menu.handle_event(
        event, MainMenu.LOCATION_RECTS[1].center
    ) is None
    assert menu.location == "City Jumps"


def test_unimplemented_navigation_shows_a_notice() -> None:
    menu = MainMenu()
    event = SimpleNamespace(
        type=pygame.MOUSEBUTTONDOWN,
        button=1,
    )
    menu.handle_event(event, (100, 430))
    assert "CHALLENGES" in menu.notice
