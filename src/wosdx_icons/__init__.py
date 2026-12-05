# The retro icons of woslicer-dx. The commands of pyproject.toml write the images to images/ and
# their work files to build/. uv installs the project in editable mode, so the package stays in
# src/ of the repository.
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build"
IMAGES = ROOT / "images"
