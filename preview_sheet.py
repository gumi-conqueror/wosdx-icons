# Put the icon sizes side by side on three backgrounds (white, classic desktop blue, dark gray),
# at their own size and enlarged with nearest-neighbor scaling so that each pixel shows.
# Usage: python preview_sheet.py [icon folder] [output file]
#   The icon folder must contain icon-<N>.png for the sizes below.
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SIZES = (256, 64, 48, 32, 24, 16)
ZOOM = {64: 3, 48: 4, 32: 6, 24: 8, 16: 12}  # Each enlarged copy is 192 pixels wide.
BACKGROUNDS = ((255, 255, 255), (58, 110, 165), (40, 42, 48))
GAP = 24


def main(icon_dir, out):
    icons = {n: Image.open(os.path.join(icon_dir, f"icon-{n}.png")).convert("RGBA") for n in SIZES}
    cols = [icons[n] for n in SIZES] + [icons[n].resize((n * z, n * z), Image.NEAREST) for n, z in ZOOM.items()]
    row_h = max(c.height for c in cols) + 2 * GAP
    width = sum(c.width for c in cols) + GAP * (len(cols) + 1)
    sheet = Image.new("RGBA", (width, row_h * len(BACKGROUNDS)))
    for r, bg in enumerate(BACKGROUNDS):
        band = Image.new("RGBA", (width, row_h), bg + (255,))
        x = GAP
        for c in cols:
            band.alpha_composite(c, (x, (row_h - c.height) // 2))
            x += c.width + GAP
        sheet.paste(band, (0, r * row_h))
    sheet.convert("RGB").save(out)
    print("sheet", out, sheet.size)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "app", "icon"),
         sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "build", "app", "sheet.png"))
