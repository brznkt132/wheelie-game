"""Tunable parameters for the lightweight prototype simulation."""

# The simulation advances at a constant rate, regardless of render FPS.
PHYSICS_HZ: int = 120
FIXED_DT: float = 1.0 / PHYSICS_HZ

# Prevent a long pause or window drag from creating an unbounded update backlog.
MAX_FRAME_TIME: float = 0.25

# Initial straight-line riding values. Wheelie and suspension parameters will
# be added in the dedicated vehicle-physics stage.
MAX_SPEED_MPS: float = 24.0
ACCELERATION_MPS2: float = 5.5
BRAKE_DECELERATION_MPS2: float = 13.0
ROLLING_RESISTANCE_MPS2: float = 0.8
