"""Window, presentation, input, and scene settings."""

# Windowed output resolution. The game UI is laid out on the logical canvas.
WINDOW_WIDTH: int = 1920
WINDOW_HEIGHT: int = 1080
WINDOW_SIZE: tuple[int, int] = (WINDOW_WIDTH, WINDOW_HEIGHT)
LOGICAL_WIDTH: int = 1280
LOGICAL_HEIGHT: int = 720
WINDOW_TITLE: str = "WHEELIE SYNDICATE"
TARGET_FPS: int = 120
START_FULLSCREEN: bool = True

KEY_THROTTLE: str = "w"
KEY_BRAKE: str = "s"
KEY_POP_WHEELIE: str = "shift"
KEY_FULLSCREEN: str = "f11"

BIKE_WHEEL_RADIUS: int = 43
BIKE_WHEELBASE: int = 226

ROAD_HORIZON_RATIO: float = 0.72
ROAD_PIXELS_PER_METER: float = 24.0
ROAD_MARKING_SPACING: float = 190.0
ROAD_MARKING_LENGTH: float = 92.0
