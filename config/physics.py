"""Tunable simulation parameters.

Gameplay and vehicle parameters will be added when the physics model is implemented.
"""

# Physics is intended to advance at a fixed 120 Hz, independent of render FPS.
PHYSICS_HZ: int = 120
FIXED_DT: float = 1.0 / PHYSICS_HZ
