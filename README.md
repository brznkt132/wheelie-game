# WHEELIE SYNDICATE

A stylized 2D electric dirt-bike wheelie game built with Python and Pygame. This build adds a full title screen inspired by a sunset coastal stunt-game menu, a rideable seafront scene, location selection, and a redesigned electric enduro rider/bike composition.

## Menu

- Press Enter or click Ride to start riding.
- Select one of the four location chips along the bottom of the title screen.
- The other navigation entries are visual placeholders and show a development notice.

## Controls

| Key | Action |
|---|---|
| W | Throttle / accelerate; lifts the front wheel in a wheelie |
| S | Brake; lowers the front wheel in a wheelie |
| SHIFT + W | Pop wheelie (requires minimum speed) |
| F11 or ALT + ENTER | Toggle fullscreen / windowed mode |
| ESC | Return to menu while riding; quit from the title screen |

The game starts in fullscreen mode. Press F11 to switch to a 1280x720 window.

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

## Current implementation

- Fixed-step motorcycle simulation at 120 Hz.
- Speed-dependent electric motor acceleration, braking, rolling resistance, and aerodynamic drag.
- Wheelie control couples forward acceleration with pitch torque.
- Vector-rendered sunset seafront, water, skyline, palms, roadside buildings, cars, and asphalt.
- Stylized rider and electric dirt bike drawn in a single rotating assembly about the rear axle.
- Menu navigation, location selection, live ride HUD, and fullscreen support.

The project is a 2D prototype. The physics is a parameter-driven approximation rather than a full rigid-body or suspension simulation.
