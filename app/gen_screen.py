# Make the screen textures: the brand waveform (teal bars and the amber slice marker) lit on a
# dark navy screen.
# Usage: python app/gen_screen.py [output folder]
#   screen.png        For the large sizes, 1024 x 768: grid, zero line, glow and a glass glare.
#   screen_<N>px.png  For the N pixel icons (N in brand.PIXEL), drawn pixel by pixel: one texture
#                     pixel becomes one icon pixel.
#   screen_<N>px_empty.png  For the empty device (N in brand.EMPTY_SIZES): only a flat line.
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import brand  # noqa: E402

W, H, SS = 1024, 768, 2  # Texture size and supersampling factor.
K = 0.74 * H * SS / 96  # Brand units to supersampled pixels: the marker (96 units) fills 74 % of the height.


def at(x, y):
    """Brand coordinates to canvas coordinates; the brand center (64, 64) is the screen center."""
    return W * SS / 2 + (x - 64) * K, H * SS / 2 + (y - 64) * K


def solid(size, color):
    return Image.new("RGB", size, color)


def large_screen():
    size = w, h = W * SS, H * SS
    # Navy base that gets darker toward the corners, as on a picture tube.
    vignette = Image.radial_gradient("L").resize(size).point(lambda v: int(v * 0.7))
    img = Image.composite(solid(size, tuple(c // 2 for c in brand.NAVY)), solid(size, brand.NAVY), vignette)

    # Faint beat lines between the bars (the marker sits on one) and a brighter zero line.
    grid = Image.new("L", size, 0)
    draw = ImageDraw.Draw(grid)
    x = 8
    while at(x, 0)[0] > 0:
        x -= 16
    while at(x, 0)[0] < w:
        gx = at(x, 0)[0]
        draw.line([(gx, 0), (gx, h)], fill=30, width=2 * SS)
        x += 16
    zy = at(0, 64)[1]
    draw.line([(0, zy), (w, zy)], fill=70, width=2 * SS)
    img = Image.composite(solid(size, brand.TEAL), img, grid)

    # The brand mark, drawn once in color and once as a mask.
    shapes, mask = Image.new("RGB", size), Image.new("L", size, 0)
    ds, dm = ImageDraw.Draw(shapes), ImageDraw.Draw(mask)
    r = brand.STROKE / 2 * K
    for x, y0, y1 in brand.BARS:
        (bx, by0), (_, by1) = at(x, y0), at(x, y1)
        for d, fill in ((ds, brand.TEAL), (dm, 255)):
            d.rounded_rectangle([bx - r, by0 - r, bx + r, by1 + r], radius=r, fill=fill)
    for x0, x1 in brand.TICKS:
        (tx0, ty), (tx1, _) = at(x0, 64), at(x1, 64)
        for d, fill in ((ds, brand.TEAL), (dm, 255)):
            d.rounded_rectangle([tx0 - r, ty - r, tx1 + r, ty + r], radius=r, fill=fill)
    mx, my0, my1 = brand.MARKER
    (px, py0), (_, py1) = at(mx, my0), at(mx, my1)
    m = brand.MARKER_W / 2 * K
    for d, fill in ((ds, brand.AMBER), (dm, 255)):
        d.rectangle([px - m, py0, px + m, py1], fill=fill)

    # Phosphor glow: two blurred copies added to the screen, then the sharp mark on top.
    near = ImageChops.multiply(shapes.filter(ImageFilter.GaussianBlur(8 * SS)), solid(size, (150,) * 3))
    far = ImageChops.multiply(shapes.filter(ImageFilter.GaussianBlur(30 * SS)), solid(size, (110,) * 3))
    img = ImageChops.add(ImageChops.add(img, near), far)
    img = Image.composite(shapes, img, mask)

    # Glass glare: a faint curved light area at the upper left that fades downward.
    glare = Image.new("L", size, 0)
    ImageDraw.Draw(glare).ellipse([-0.55 * w, -1.45 * h, 0.95 * w, 0.36 * h], fill=255)
    fade = Image.linear_gradient("L").resize(size).point(lambda v: int((255 - v) * 0.085))
    glare = ImageChops.multiply(glare.filter(ImageFilter.GaussianBlur(18 * SS)), fade)
    img = Image.composite(solid(size, (255, 255, 255)), img, glare)
    return img.resize((W, H), Image.LANCZOS)


def pixel_screen(spec):
    columns, width = brand.pixel_columns(spec)
    rows = spec["rows"]
    img = Image.new("RGB", (width, rows), brand.NAVY)
    draw = ImageDraw.Draw(img)
    if spec["zero"]:
        draw.line([(0, rows // 2), (width - 1, rows // 2)], fill=brand.ZERO_LINE)
    for x, w, height, color in columns:
        top = (rows - height) // 2
        draw.rectangle([x, top, x + w - 1, top + height - 1], fill=color)
    return img


def empty_screen(spec):
    """The screen of the empty device: a flat line across the middle row."""
    _, width = brand.pixel_columns(spec)
    rows = spec["rows"]
    img = Image.new("RGB", (width, rows), brand.NAVY)
    ImageDraw.Draw(img).line([(0, rows // 2), (width - 1, rows // 2)], fill=brand.EMPTY_LINE)
    return img


def main(out):
    os.makedirs(out, exist_ok=True)
    large_screen().save(os.path.join(out, "screen.png"))
    for n, spec in brand.PIXEL.items():
        pixel_screen(spec).save(os.path.join(out, f"screen_{n}px.png"))
    for n in brand.EMPTY_SIZES:
        empty_screen(brand.PIXEL[n]).save(os.path.join(out, f"screen_{n}px_empty.png"))
    print("screens", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "build", "app"))
