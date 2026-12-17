"""Tunable parameters for the lightweight prototype simulation."""

import math

# The simulation advances at a constant rate, regardless of render FPS.
PHYSICS_HZ: int = 120
FIXED_DT: float = 1.0 / PHYSICS_HZ

# Prevent a long pause or window drag from creating an unbounded update backlog.
MAX_FRAME_TIME: float = 0.25

# Straight-line riding.
MAX_SPEED_MPS: float = 24.0
ACCELERATION_MPS2: float = 5.5
BRAKE_DECELERATION_MPS2: float = 13.0
ROLLING_RESISTANCE_MPS2: float = 0.8

# Pop wheelie can only be triggered once the bike has enough forward speed.
MIN_POP_SPEED_MPS: float = 4.0
POP_WHEELIE_ANGULAR_VELOCITY: float = 1.35

# Wheelie balance model.
# Positive angular values raise the front wheel. Gravity naturally lowers it.
WHEELIE_GRAVITY_ANGULAR_ACCEL: float = 4.2
WHEELIE_THROTTLE_ANGULAR_ACCEL: float = 5.5
WHEELIE_BRAKE_ANGULAR_ACCEL: float = 10.0
WHEELIE_ANGULAR_DAMPING: float = 2.8

# Temporary safety bound for this physics stage. The fall state will replace
# this clamp in the next gameplay stage.
MAX_WHEELIE_ANGLE_RAD: float = math.radians(82.0)
WHEELIE_LANDING_ANGLE_RAD: float = math.radians(0.5)

# The throttle and brake are pitch controls during wheelie, so the bike coasts
# forward with only a small rolling resistance while in that state.
WHEELIE_ROLLING_RESISTANCE_MPS2: float = 0.25
