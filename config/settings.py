"""Window, presentation, input, and scene settings."""

WINDOW_WIDTH: int = 1280
WINDOW_HEIGHT: int = 720
WINDOW_SIZE: tuple[int, int] = (WINDOW_WIDTH, WINDOW_HEIGHT)
WINDOW_TITLE: str = "SURRON // WHEELIE SESSION"
TARGET_FPS: int = 120
START_FULLSCREEN: bool = True

KEY_THROTTLE: str = "w"
KEY_BRAKE: str = "s"
KEY_POP_WHEELIE: str = "shift"
KEY_FULLSCREEN: str = "f11"

# Electric enduro proportions, in reference-canvas pixels.
BIKE_WHEEL_RADIUS: int = 42
BIKE_WHEELBASE: int = 226

# Track presentation and scrolling motion cues.
ROAD_HORIZON_RATIO: float = 0.72
ROAD_PIXELS_PER_METER: float = 24.0
ROAD_MARKING_SPACING: float = 190.0
ROAD_MARKING_LENGTH: float = 92.0
