# Wheelie Game

A small local 2D motorcycle wheelie prototype built with Python and Pygame.

## Current status

**First wheelie physics stage.** The project opens a Pygame window, draws a simple motorcycle and rider on a flat scrolling road, supports acceleration and braking, and now includes a first playable pop-wheelie balance model with a rear-wheel distance counter.

The fall animation, restart flow, suspension dynamics, and terrain are not implemented yet. The current HUD shows distance accumulated while the bike is in WHEELIE mode.

## Controls

| Key | RIDING | WHEELIE |
|---|---|---|
| `W` | Accelerate | Raise the front wheel |
| `S` | Brake | Lower the front wheel |
| `SHIFT + W` | Initiate pop wheelie (requires minimum speed) | No additional action |
| `Esc` | Quit | Quit |

During a wheelie, forward speed gradually decreases from rolling resistance. W and S are reserved for pitch control, as agreed for this prototype.

The front wheel returns to the road when the pitch falls back to the landing threshold. The current maximum wheelie angle is a temporary safety clamp; the fall state will replace it in a later stage.

## Run locally

Python 3.10 or newer is recommended.

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies and run:

```bash
python -m pip install -r requirements.txt
python main.py
```

Run the headless simulation tests:

```bash
python -m pytest
```

## Project structure

```text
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
├── requirements.txt
└── README.md
```

## Technical principles

- Physics uses a fixed timestep of `1 / 120` second, independent of render FPS.
- The balance model is lightweight and parameter-driven; it does not use a rigid-body physics engine.
- Rendering does not mutate simulation state. The whole motorcycle/rider drawing rotates around the rear axle.
- Tunable simulation values live in `config/physics.py`.
- Resource paths are resolved relative to the project in `config/paths.py`.
- Changes are split into focused development stages and commits.
