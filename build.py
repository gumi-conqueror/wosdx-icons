# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
# Rebuild the app icon: screen textures, Blender renders, icon files, the pictures of the empty
# device and the preview sheet.
# Usage: uv run build.py
#   Blender comes from the BLENDER environment variable, then PATH, then the default Windows
#   install of Blender 5.3. Blender logs go to build/app/blender-*.log.
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build", "app")
ICON = os.path.join(HERE, "app", "icon")
PICTURE = os.path.join(HERE, "app", "picture")
WINDOWS_DEFAULT = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"


def blender():
    path = os.environ.get("BLENDER") or shutil.which("blender") or WINDOWS_DEFAULT
    if not shutil.which(path):
        sys.exit(f"Blender not found at {path}. Set BLENDER to the Blender executable.")
    return path


def render(name, *args):
    log = os.path.join(BUILD, f"blender-{name}.log")
    with open(log, "w", encoding="utf-8") as f:
        done = subprocess.run([blender(), "-b", "--factory-startup", "--python-exit-code", "1",
                               "-P", os.path.join(HERE, "app", "build_scene.py"), "--", *args],
                              stdout=f, stderr=subprocess.STDOUT)
    if done.returncode:
        sys.exit(f"Blender failed for {name}; see {log}")
    print("rendered", name)


def main():
    sys.path.insert(0, os.path.join(HERE, "app"))
    import brand
    import gen_screen
    import pack_icons
    import preview_sheet

    gen_screen.main(BUILD)
    render("large")
    for n in brand.PIXEL:
        render(str(n), "--px", str(n))
    for n in brand.EMPTY_SIZES:
        render(f"{n}-empty", "--px", str(n), "--empty")
    pack_icons.main(BUILD, ICON, PICTURE)
    preview_sheet.main(ICON, os.path.join(BUILD, "sheet.png"))


if __name__ == "__main__":
    main()
