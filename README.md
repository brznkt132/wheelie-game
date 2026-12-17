# WHEELIE SYNDICATE

A stylized 2D electric dirt-bike wheelie game built with Python and Pygame.

## Current riding model

- Speed-dependent electric motor acceleration, braking, rolling resistance, and aerodynamic drag.
- Wheelie control couples forward motor acceleration with pitch torque.
- Separate front-fork and rear-shock spring/damper states with bounded travel.
- Throttle/braking transfer load across the chassis and move the rider's upper body.
- Landing from a wheelie sends a compression impulse through both suspension units.
- Procedural road undulations excite the suspension at speed.
- Wheel spokes, tread blocks, and brake rotors rotate from integrated tyre travel.
- Flexible front mudguard and rear tail fender are drawn as smooth multi-segment curves.
- Sunset seafront title screen, location colour themes, navigation and ride HUD.

## Controls

| Key | Action |
|---|---|
| W | Throttle / accelerate; lifts the front wheel in a wheelie |
| S | Brake; lowers the front wheel in a wheelie |
| SHIFT + W | Pop wheelie (requires minimum speed) |
| F11 or ALT + ENTER | Toggle fullscreen / windowed mode |
| ESC | Return to menu while riding; quit from the title screen |

The game starts in fullscreen mode. Press F11 to switch to a 1280x720 window. The title menu also allows location selection with the four lower chips or keys 1–4. Press Enter or click Ride to start.

## Run locally

Python 3.12 is recommended on Windows for Pygame wheel compatibility.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
~~~

Run the headless simulation tests:

~~~powershell
.\.venv\Scripts\python.exe -m pytest
~~~

## Technical notes

- The simulation uses a fixed timestep of 1/120 second.
- The model is a parameter-driven approximation, not a full rigid-body simulator.
- Front/rear suspension are spring-damper systems with acceleration weight transfer, road excitation and landing compression.
- Rider lean is smoothed as a damped body state instead of being fixed in the sprite.
- Wheel animation is integrated from actual travelled distance.
- The 1280x720 reference canvas scales to the active display.
