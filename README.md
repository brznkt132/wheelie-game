# SURRON // WHEELIE SESSION

A 2D electric enduro / wheelie game built with Python and Pygame. The bike uses a Surron-inspired electric dirt-bike silhouette and a black/yellow race livery.

## Gameplay

- Electric motor acceleration with a speed-dependent torque curve.
- Wheelie mode combines forward motor drive and rear-wheel pitch control.
- Braking slows the bike and adds a strong front-down pitch correction.
- Air drag and rolling resistance act when coasting.
- The complete rider and bike rotate around the rear axle.
- The HUD shows speed, riding mode, pitch angle, and rear-wheel distance.

## Controls

| Key | Action |
|---|---|
| W | Throttle / accelerate; also lifts the front wheel during a wheelie |
| S | Brake; also lowers the front wheel during a wheelie |
| SHIFT + W | Pop wheelie (requires minimum speed) |
| F11 or ALT + ENTER | Toggle fullscreen / windowed mode |
| ESC | Quit |

The game starts in fullscreen mode. Press F11 to switch to a 1280x720 window.

## Run locally

Python 3.12 is recommended on Windows for the best compatibility with Pygame wheels.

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

## Project structure

~~~text
wheelie-game/
├── main.py
├── config/
│   ├── physics.py
│   ├── settings.py
│   └── paths.py
├── game/
│   ├── bike.py
│   ├── road.py
│   └── renderer.py
├── assets/
│   ├── sprites/
│   └── sounds/
├── tests/
│   └── test_bike.py
├── .gitignore
└── requirements.txt
~~~

## Technical notes

- The simulation uses a fixed timestep of 1/120 second.
- The physics is a lightweight parameter-driven model, not a full rigid-body simulator.
- Rendering uses a 1280x720 reference canvas and scales to the active display.
- Fullscreen is enabled at launch; the windowed resolution is 1280x720.
