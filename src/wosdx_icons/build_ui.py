# The retro interface icons and pictures. `build-ui` writes images/icons/<name>-<N>.png for
# N = 16, 24 and 32, the frames of the pictures of ui_pictures.py, and the preview sheets in
# build/ui/.
from PIL import Image

from . import BUILD, IMAGES, ui_icons, ui_pictures

ICON = IMAGES / "icons"
DEVICE = IMAGES / "devices"
PICTURE = IMAGES / "pictures"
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


def picture_sheets(rows, zoom_path, native_path, high=192, scale=2):
    """The frames of each picture in a row: enlarged to `high` pixels on the classic face, and at
    their size on each surface, enlarged `scale` times."""
    big = [[f.resize((f.width * (high // f.height), high), Image.NEAREST) for f in frames]
           for frames in rows]
    widths = [max(row[i].width for row in big) for i in range(len(ui_pictures.SCALES))]
    sheet = Image.new("RGBA", (sum(widths) + GAP * (len(widths) + 1), len(rows) * (high + GAP) + GAP),
                      SURFACES[0] + (255,))
    for r, row in enumerate(big):
        x = GAP
        for i, frame in enumerate(row):
            sheet.alpha_composite(frame, (x, GAP + r * (high + GAP)))
            x += widths[i] + GAP
    sheet.save(zoom_path)
    cell_w = max(f.width for frames in rows for f in frames) + 8
    cell_h = max(f.height for frames in rows for f in frames) + 8
    band = len(ui_pictures.SCALES) * cell_w + 8
    native = Image.new("RGBA", (len(SURFACES) * band, len(rows) * cell_h + 8), (255, 255, 255, 255))
    for s, color in enumerate(SURFACES):
        native.paste(color + (255,), (s * band, 0, (s + 1) * band, native.height))
        for r, frames in enumerate(rows):
            for i, frame in enumerate(frames):
                native.alpha_composite(frame, (s * band + 8 + i * cell_w, 8 + r * cell_h))
    native.resize((native.width * scale, native.height * scale), Image.NEAREST).save(native_path)


def main():
    for folder in (ICON, DEVICE, PICTURE, WORK):
        folder.mkdir(parents=True, exist_ok=True)
    names = list(ui_icons.ICONS)
    for name in names:
        for n in ui_icons.SIZES:
            ui_icons.draw(name, n).save(ICON / f"{name}-{n}.png")
    half = (len(names) + 1) // 2
    zoom_sheet(names[:half], WORK / "zoom-1.png")
    zoom_sheet(names[half:], WORK / "zoom-2.png")
    native_sheet(names, WORK / "native.png")
    # The device pictures have a width and a height in their names; the other pictures are square.
    rows = []
    for name, picture in ui_pictures.DEVICES.items():
        rows.append(ui_pictures.frames(*picture))
        for frame in rows[-1]:
            frame.save(DEVICE / f"{name}-{frame.width}x{frame.height}.png")
    for name, picture in ui_pictures.PICTURES.items():
        rows.append(ui_pictures.frames(*picture))
        for frame in rows[-1]:
            frame.save(PICTURE / f"{name}-{frame.width}.png")
    picture_sheets(rows, WORK / "pictures-zoom.png", WORK / "pictures-native.png")
    print("wrote", len(names), "icons and", len(rows), "pictures to", IMAGES)
