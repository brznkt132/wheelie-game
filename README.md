# Wheelie Game

A small local 2D motorcycle wheelie prototype built with Python and Pygame.

## Current status

**Runnable driving skeleton.** The project opens a Pygame window, draws a simple motorcycle and rider on a flat scrolling road, and supports basic acceleration and braking.

The pop wheelie, balance model, suspension, fall state, restart flow, and wheelie-distance score are planned for the next gameplay stages and are not implemented yet.

## Controls

| Key | Action |
|---|---|
| `W` | Accelerate |
| `S` | Brake |
| `Esc` | Quit |

`SHIFT` + `W` will initiate the pop wheelie once the wheelie physics stage is implemented. `R` will be used for restart after the fall/result flow is added.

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
- The initial straight-line model is lightweight and parameter-driven.
- Rendering does not mutate simulation state.
- Tunable simulation values live in `config/physics.py`.
- Resource paths are resolved relative to the project in `config/paths.py`.
- Changes are split into focused development stages and commits.
