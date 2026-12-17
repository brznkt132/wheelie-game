"""Project-relative resource paths."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = PROJECT_ROOT / "assets"
SPRITES_DIR = ASSETS_DIR / "sprites"
SOUNDS_DIR = ASSETS_DIR / "sounds"


def asset_path(*parts: str) -> Path:
    """Return a path inside the assets directory."""
    return ASSETS_DIR.joinpath(*parts)
