"""Window, presentation, input, and simple scene settings."""

WINDOW_WIDTH: int = 1280
WINDOW_HEIGHT: int = 720
WINDOW_SIZE: tuple[int, int] = (WINDOW_WIDTH, WINDOW_HEIGHT)
WINDOW_TITLE: str = "Wheelie Game"
TARGET_FPS: int = 60

KEY_THROTTLE: str = "w"
KEY_BRAKE: str = "s"
KEY_POP_WHEELIE: str = "shift"
KEY_RESTART: str = "r"

# First-pass geometric proportions for the placeholder motorcycle.
BIKE_WHEEL_RADIUS: int = 35
BIKE_WHEELBASE: int = 188

# Flat-road presentation and horizontal motion cues.
ROAD_HORIZON_RATIO: float = 0.70
ROAD_PIXELS_PER_METER: float = 18.0
ROAD_MARKING_SPACING: float = 150.0
ROAD_MARKING_LENGTH: float = 72.0
