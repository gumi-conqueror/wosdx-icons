# The retro interface icons. `build-ui` writes images/icons/<name>-<N>.png for N = 16, 24 and 32,
# and the preview sheets in build/ui/.
from PIL import Image

from . import BUILD, IMAGES, ui_icons

ICON = IMAGES / "icons"
WORK = BUILD / "ui"
# Surfaces of the themes in the core repository (src/app/styles.css): classic face, light chrome,
# dark chrome and the dark panel header.
SURFACES = ((0xD4, 0xD0, 0xC8), (0xDC, 0xDE, 0xE3), (0x2B, 0x2D, 0x36), (0x3B, 0x3D, 0x48))
ZOOM_CELL = 96
GAP = 8


def zoom_sheet(names, path):
    """Each icon in a row: the 16, 24 and 32 pixel frames, each enlarged to 96 pixels."""
    width = len(ui_icons.SIZES) * (ZOOM_CELL + GAP) + GAP
    sheet = Image.new("RGBA", (width, len(names) * (ZOOM_CELL + GAP) + GAP), SURFACES[0] + (255,))
    for row, name in enumerate(names):
        for col, n in enumerate(ui_icons.SIZES):
            img = Image.open(ICON / f"{name}-{n}.png")
            big = img.resize((ZOOM_CELL, ZOOM_CELL), Image.NEAREST)
            sheet.alpha_composite(big, (GAP + col * (ZOOM_CELL + GAP), GAP + row * (ZOOM_CELL + GAP)))
    sheet.save(path)


def native_sheet(names, path, scale=2):
    """Each icon at its real size on each surface, then enlarged `scale` times."""
    cell = 32 + 8
    band = len(ui_icons.SIZES) * cell + 8
    sheet = Image.new("RGBA", (len(SURFACES) * band, len(names) * cell + 8), (255, 255, 255, 255))
    for s, color in enumerate(SURFACES):
        sheet.paste(color + (255,), (s * band, 0, (s + 1) * band, sheet.height))
        for row, name in enumerate(names):
            for col, n in enumerate(ui_icons.SIZES):
                img = Image.open(ICON / f"{name}-{n}.png")
                sheet.alpha_composite(img, (s * band + 8 + col * cell, 8 + row * cell))
    sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST).save(path)


def main():
    ICON.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    names = list(ui_icons.ICONS)
    for name in names:
        for n in ui_icons.SIZES:
            ui_icons.draw(name, n).save(ICON / f"{name}-{n}.png")
    half = (len(names) + 1) // 2
    zoom_sheet(names[:half], WORK / "zoom-1.png")
    zoom_sheet(names[half:], WORK / "zoom-2.png")
    native_sheet(names, WORK / "native.png")
    print("wrote", len(names), "icons to", ICON)
