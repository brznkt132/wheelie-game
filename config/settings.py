"""Window, presentation, and input settings."""

WINDOW_WIDTH: int = 1280
WINDOW_HEIGHT: int = 720
WINDOW_SIZE: tuple[int, int] = (WINDOW_WIDTH, WINDOW_HEIGHT)
WINDOW_TITLE: str = "Wheelie Game"
TARGET_FPS: int = 60

# Key names are kept as strings here so this module does not depend on Pygame.
KEY_THROTTLE: str = "w"
KEY_BRAKE: str = "s"
KEY_POP_WHEELIE: str = "shift"
KEY_RESTART: str = "r"
