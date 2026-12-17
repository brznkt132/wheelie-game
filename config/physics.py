"""Tunable parameters for the electric enduro and suspension simulation."""

import math

PHYSICS_HZ: int = 120
FIXED_DT: float = 1.0 / PHYSICS_HZ
MAX_FRAME_TIME: float = 0.25

MAX_SPEED_MPS: float = 32.0
ACCELERATION_MPS2: float = 7.2
WHEELIE_ACCELERATION_MPS2: float = 6.0
BRAKE_DECELERATION_MPS2: float = 15.0
ROLLING_RESISTANCE_MPS2: float = 0.48
AERO_DRAG_MPS2_PER_MPS2: float = 0.006

MIN_POP_SPEED_MPS: float = 4.0
POP_WHEELIE_ANGULAR_VELOCITY: float = 1.55

WHEELIE_GRAVITY_ANGULAR_ACCEL: float = 4.0
WHEELIE_THROTTLE_ANGULAR_ACCEL: float = 8.6
WHEELIE_BRAKE_ANGULAR_ACCEL: float = 11.5
WHEELIE_ANGULAR_DAMPING: float = 3.0
MAX_WHEELIE_ANGLE_RAD: float = math.radians(80.0)
WHEELIE_LANDING_ANGLE_RAD: float = math.radians(0.5)

# Spring/damper values are expressed in world units (metres and seconds).
FRONT_SUSPENSION_SAG_M: float = 0.055
REAR_SUSPENSION_SAG_M: float = 0.068
FRONT_SUSPENSION_STIFFNESS: float = 205.0
REAR_SUSPENSION_STIFFNESS: float = 185.0
FRONT_SUSPENSION_DAMPING: float = 22.0
REAR_SUSPENSION_DAMPING: float = 20.0
FRONT_SUSPENSION_MAX_TRAVEL_M: float = 0.155
REAR_SUSPENSION_MAX_TRAVEL_M: float = 0.145
SUSPENSION_BUMP_FORCE: float = 0.85

# Rider is a damped body mass that shifts against acceleration and pitch.
RIDER_LEAN_STIFFNESS: float = 20.0
RIDER_LEAN_DAMPING: float = 8.5
RIDER_MAX_LEAN_RAD: float = math.radians(29.0)

# Effective rolling radius used to integrate tyre rotation.
WHEEL_RADIUS_M: float = 0.34
