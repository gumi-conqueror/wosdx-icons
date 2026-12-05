# The app icon. `build-app` makes the screen textures, renders the scene in Blender and writes the
# icon files, the pictures of the empty device and the preview sheet. `open-scene` shows the scene
# in the Blender window instead, for viewing only.
# Blender comes from the BLENDER environment variable, then PATH, then the default Windows install
# of Blender 5.3.
import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import BUILD, IMAGES, brand, gen_screen, pack_icons, preview_sheet

WORK = BUILD / "app"
ICON = IMAGES / "app-icon"
PICTURE = IMAGES / "pictures"
SCENE = Path(__file__).with_name("build_scene.py")
WINDOWS_DEFAULT = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"


def blender(args, background=True, **kwargs):
    """Run the scene script in Blender with `args` and return the exit code."""
    path = os.environ.get("BLENDER") or shutil.which("blender") or WINDOWS_DEFAULT
    if not shutil.which(path):
        sys.exit(f"Blender not found at {path}. Set BLENDER to the Blender executable.")
    command = [path, *(["-b"] if background else []), "--factory-startup", "--python-exit-code", "1",
               "-P", str(SCENE), "--", *args]
    return subprocess.run(command, **kwargs).returncode


def render(name, *args):
    log = WORK / f"blender-{name}.log"
    with open(log, "w", encoding="utf-8") as f:
        if blender(args, stdout=f, stderr=subprocess.STDOUT):
            sys.exit(f"Blender failed for {name}; see {log}")
    print("rendered", name)


def main():
    gen_screen.main(WORK)
    render("large")
    for n in brand.PIXEL:
        render(str(n), "--px", str(n))
    for n in brand.EMPTY_SIZES:
        render(f"{n}-empty", "--px", str(n), "--empty")
    pack_icons.main(WORK, ICON, PICTURE)
    preview_sheet.main(ICON, WORK / "sheet.png")


def open_scene():
    """open-scene [--px N [--empty]]: the scene of build-app in the Blender window."""
    gen_screen.main(WORK)
    sys.exit(blender(["--gui", *sys.argv[1:]], background=False))
