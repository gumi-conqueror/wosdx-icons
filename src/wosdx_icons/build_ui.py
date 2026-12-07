# The retro interface icons and pictures. `build-ui` writes images/icons/<name>-<N>.png for
# N = 16, 24 and 32, images/controls/<name>-<N>.png for N = 24, 36 and 48, the YuanCon images of
# ui_yuancon.py in images/yuancon/, the mouse icons and the key cap frames of ui_mouse.py in
# images/mouse/ and images/keycap/, the frames of the pictures of ui_pictures.py, and the preview
# sheets in build/ui/.
from PIL import Image

from . import BUILD, IMAGES, ui_controls, ui_icons, ui_mouse, ui_pictures, ui_toolbar, ui_yuancon

ICON = IMAGES / "icons"
CONTROL = IMAGES / "controls"
YUANCON = IMAGES / "yuancon"
MOUSE = IMAGES / "mouse"
KEYCAP = IMAGES / "keycap"
DEVICE = IMAGES / "devices"
PICTURE = IMAGES / "pictures"
WORK = BUILD / "ui"
# Surfaces of the themes in the core repository (src/app/styles.css): classic face, light chrome,
# dark chrome and the dark panel header.
SURFACES = ((0xD4, 0xD0, 0xC8), (0xDC, 0xDE, 0xE3), (0x2B, 0x2D, 0x36), (0x3B, 0x3D, 0x48))
GAP = 8


def zoom_sheet(names, path, folder=ICON, sizes=ui_icons.SIZES, per_row=1):
    """The frames of each icon side by side, each enlarged to three times the largest frame,
    `per_row` icons in a row."""
    cell = 3 * max(sizes)
    group = len(sizes) * (cell + GAP) + GAP
    rows = -(-len(names) // per_row)
    sheet = Image.new("RGBA", (per_row * group, rows * (cell + GAP) + GAP), SURFACES[0] + (255,))
    for i, name in enumerate(names):
        row, column = divmod(i, per_row)
        for j, n in enumerate(sizes):
            big = Image.open(folder / f"{name}-{n}.png").resize((cell, cell), Image.NEAREST)
            sheet.alpha_composite(big, (column * group + GAP + j * (cell + GAP),
                                        GAP + row * (cell + GAP)))
    sheet.save(path)


def native_sheet(names, path, folder=ICON, sizes=ui_icons.SIZES, per_row=1, scale=2):
    """The frames of each icon at their size on each surface, `per_row` icons in a row, then
    the sheet enlarged `scale` times."""
    cell = max(sizes) + 8
    band = per_row * len(sizes) * cell + 8
    rows = -(-len(names) // per_row)
    sheet = Image.new("RGBA", (len(SURFACES) * band, rows * cell + 8), (255, 255, 255, 255))
    for s, color in enumerate(SURFACES):
        sheet.paste(color + (255,), (s * band, 0, (s + 1) * band, sheet.height))
        for i, name in enumerate(names):
            row, column = divmod(i, per_row)
            for j, n in enumerate(sizes):
                img = Image.open(folder / f"{name}-{n}.png")
                sheet.alpha_composite(img, (s * band + 8 + (column * len(sizes) + j) * cell,
                                            8 + row * cell))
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


def key_sample(scale, width=32, height=24):
    """A key of width x height CSS pixels at a display scale, with the key cap frame stretched as
    a CSS border image stretches it."""
    frame = ui_mouse.keycap(scale)
    t, b = round(2 * scale), round(4 * scale)
    w, h = round(width * scale), round(height * scale)
    key = Image.new("RGBA", (w, h))
    columns = (((0, t), (0, t)), ((t, frame.width - t), (t, w - t)),
               ((frame.width - t, frame.width), (w - t, w)))
    rows = (((0, t), (0, t)), ((t, frame.height - b), (t, h - b)),
            ((frame.height - b, frame.height), (h - b, h)))
    for (sx0, sx1), (tx0, tx1) in columns:
        for (sy0, sy1), (ty0, ty1) in rows:
            piece = frame.crop((sx0, sy0, sx1, sy1)).resize((tx1 - tx0, ty1 - ty0), Image.NEAREST)
            key.alpha_composite(piece, (tx0, ty0))
    return key


def main():
    for folder in (ICON, CONTROL, YUANCON, MOUSE, KEYCAP, DEVICE, PICTURE, WORK):
        folder.mkdir(parents=True, exist_ok=True)
    names = list(ui_icons.ICONS)
    for name in names:
        for n in ui_icons.SIZES:
            ui_icons.draw(name, n).save(ICON / f"{name}-{n}.png")
    half = (len(names) + 1) // 2
    zoom_sheet(names[:half], WORK / "zoom-1.png")
    zoom_sheet(names[half:], WORK / "zoom-2.png")
    native_sheet(names, WORK / "native.png")
    # The icons of the toolbar commands go to the same folder, so their names are different.
    tools = list(ui_toolbar.ICONS)
    assert not set(tools) & set(names), "an icon name is used twice"
    for name in tools:
        for n in ui_icons.SIZES:
            ui_toolbar.draw(name, n).save(ICON / f"{name}-{n}.png")
    zoom_sheet(tools, WORK / "toolbar-zoom.png", per_row=2)
    native_sheet(tools, WORK / "toolbar-native.png", per_row=2)
    names += tools
    controls = list(ui_controls.CONTROLS)
    for name in controls:
        for n in ui_controls.SIZES:
            ui_controls.draw(name, n).save(CONTROL / f"{name}-{n}.png")
    zoom_sheet(controls, WORK / "controls-zoom.png", CONTROL, ui_controls.SIZES, per_row=4)
    native_sheet(controls, WORK / "controls-native.png", CONTROL, ui_controls.SIZES, per_row=2)
    # The turntable icons are square; the layers of the YuanCon picture have a width and a height
    # in their names. The sheets show the picture with all its layers.
    turntables = list(ui_yuancon.CONTROLS)
    for name in turntables:
        for n in ui_yuancon.SIZES:
            ui_yuancon.draw(name, n).save(YUANCON / f"{name}-{n}.png")
    zoom_sheet(turntables, WORK / "yuancon-zoom.png", YUANCON, ui_yuancon.SIZES, per_row=2)
    native_sheet(turntables, WORK / "yuancon-native.png", YUANCON, ui_yuancon.SIZES, per_row=2)
    layers = ui_yuancon.layers()
    for name, frames in layers.items():
        for frame in frames:
            frame.save(YUANCON / f"{name}-{frame.width}x{frame.height}.png")
    stacks = [[], [], []]
    for i, base in enumerate(layers["yuancon"]):
        stacks[0].append(base)
        for stack, parts in ((stacks[1], ["key0", "key2", "key4", "key6", "positive"]),
                             (stacks[2], ["key1", "key3", "key5", "negative"])):
            frame = base.copy()
            for part in parts:
                frame.alpha_composite(layers[f"yuancon-{part}"][i])
            stack.append(frame)
    picture_sheets(stacks, WORK / "yuancon-picture-zoom.png", WORK / "yuancon-picture-native.png",
                   high=384, scale=1)
    # The mouse icons and the key cap frames have a width and a height in their names. The sheets
    # show the mouse icons, then a key of 32 x 24 CSS pixels with the key cap frame.
    mice = []
    for name in ui_mouse.MICE:
        mice.append([ui_mouse.draw(name, n) for n in ui_mouse.SIZES])
        for frame in mice[-1]:
            frame.save(MOUSE / f"{name}-{frame.width}x{frame.height}.png")
    for scale in ui_pictures.SCALES:
        frame = ui_mouse.keycap(scale)
        frame.save(KEYCAP / f"keycap-{frame.width}x{frame.height}.png")
    picture_sheets(mice + [[key_sample(scale) for scale in ui_pictures.SCALES]],
                   WORK / "mouse-zoom.png", WORK / "mouse-native.png", high=144)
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
    print("wrote", len(names), "icons,", len(controls), "controller icons,",
          len(turntables) + len(layers), "YuanCon images,", len(mice), "mouse icons, the key cap and",
          len(rows), "pictures to", IMAGES)
