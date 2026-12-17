# Wheelie Game

A small local 2D motorcycle wheelie prototype built with Python and Pygame.

## Project status

**Scaffold stage.** The repository structure and configuration are being established. Gameplay, physics, rendering, and controls have not been implemented yet.

## Planned first prototype

- Start from a stationary motorcycle on two wheels.
- Accelerate with `W` and brake with `S` during normal riding.
- Use `SHIFT` together with `W` to initiate a pop wheelie.
- During a wheelie, use `W` to raise the front and `S` to lower it.
- Start on a completely flat road.
- Fall when the motorcycle rotates too far backwards.
- Show a short fall/result sequence; restart with `R`.
- Count distance travelled while riding on the rear wheel.

These controls describe the agreed design; they are not implemented yet.

## Planned technical approach

- Python + Pygame.
- Fixed physics timestep: `1 / 120` second.
- Lightweight, parameter-driven balance model; no external rigid-body physics engine.
- Rendering kept separate from simulation.
- Initial road is flat; additional maps and terrain will be considered later.

## Planned structure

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
├── .gitignore
├── requirements.txt
└── README.md
```

## Development setup

Python 3.10 or newer is the intended baseline.

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\\Scripts\\Activate.ps1
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

The game entry point will become runnable after the application bootstrap is implemented.

## Development principles

- Keep simulation and rendering independent.
- Advance physics with a fixed timestep, independent of render FPS.
- Keep tunable physics values in `config/physics.py`.
- Make focused changes and commit each completed development stage separately.
