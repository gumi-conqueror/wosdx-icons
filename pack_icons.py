# Make the icon files from the renders. The large sizes are scaled down from the large render;
# the pixel sizes (brand.PIXEL) are the pixel-aligned renders. Sizes with room get a soft shadow.
# The pictures of the empty device (brand.EMPTY_SIZES) are made in the same way.
# Usage: python pack_icons.py [render folder] [icon folder] [picture folder]
#   The render folder must contain render_large.png, render_<N>.png and render_<N>_empty.png
#   from app/build_scene.py.
import os
import sys

from PIL import Image, ImageChops, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "app"))
import brand  # noqa: E402

LARGE = (1024, 512, 256, 128)
ICO = (256, 64, 48, 32, 24, 16)
# Shadow of each pixel size: offset to the lower right, blur radius, opacity. 16 has no room.
PIXEL_SHADOW = {64: (1, 1.0, 0.32), 48: (1, 0.7, 0.30), 32: (1, 0, 0.18), 24: (1, 0, 0.16)}
EDGE = (0x40, 0x40, 0x40)  # The darkest bevel edge of the classic theme (--wos-dark-shadow in core).
EDGE_LIGHT, EDGE_DARK = 0.25, 0.55  # Edge strength at the top and left, and at the bottom and right.


def outline(im):
    """Darken the outermost pixels like a classic bevel, so the light shell shows on white."""
    solid = im.getchannel("A").point(lambda v: 255 if v >= 128 else 0)

    def open_toward(dx, dy):  # 255 where the neighbor at (dx, dy) is outside the icon.
        return ImageChops.invert(ImageChops.offset(solid, -dx, -dy))

    top_left = ImageChops.multiply(solid, ImageChops.lighter(open_toward(-1, 0), open_toward(0, -1)))
    bottom_right = ImageChops.multiply(solid, ImageChops.lighter(open_toward(1, 0), open_toward(0, 1)))
    mask = ImageChops.lighter(top_left.point(lambda v: int(v * EDGE_LIGHT)),
                              bottom_right.point(lambda v: int(v * EDGE_DARK)))
    out = Image.composite(Image.new("RGB", im.size, EDGE), im.convert("RGB"), mask)
    out.putalpha(im.getchannel("A"))
    return out


def shadow(im, dx, dy, blur, opacity):
    """Put a soft shadow, moved to the lower right, under the icon."""
    a = Image.new("L", im.size, 0)
    a.paste(im.getchannel("A"), (dx, dy))
    if blur:
        a = a.filter(ImageFilter.GaussianBlur(blur))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: int(v * opacity)))
    return Image.alpha_composite(sh, im)


def large(src, n):
    im = src.crop(src.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox())
    scale = n * 0.90 / max(im.size)
    im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
    canvas = Image.new("RGBA", (n, n))
    canvas.paste(im, ((n - im.width) // 2 - round(n * 0.012), (n - im.height) // 2 - round(n * 0.018)))
    return shadow(canvas, max(1, round(n * 0.012)), max(1, round(n * 0.022)), n * 0.018, 0.35)


def pixel(src_dir, n, variant=""):
    im = outline(Image.open(os.path.join(src_dir, f"render_{n}{variant}.png")).convert("RGBA"))
    if n not in PIXEL_SHADOW:
        return im
    offset, blur, opacity = PIXEL_SHADOW[n]
    return shadow(im, offset, offset, blur, opacity)


def main(src_dir, out_dir, picture_dir):
    os.makedirs(out_dir, exist_ok=True)
    src = Image.open(os.path.join(src_dir, "render_large.png")).convert("RGBA")
    icons = {n: large(src, n) for n in LARGE}
    icons.update({n: pixel(src_dir, n) for n in brand.PIXEL})
    for n, im in icons.items():
        im.save(os.path.join(out_dir, f"icon-{n}.png"))
    icons[ICO[0]].save(os.path.join(out_dir, "icon.ico"), sizes=[(n, n) for n in ICO],
                       append_images=[icons[n] for n in ICO[1:]])
    print("icons", out_dir, sorted(icons))
    os.makedirs(picture_dir, exist_ok=True)
    for n in brand.EMPTY_SIZES:
        pixel(src_dir, n, "_empty").save(os.path.join(picture_dir, f"empty-{n}.png"))
    print("pictures", picture_dir, brand.EMPTY_SIZES)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "build", "app"),
         sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "app", "icon"),
         sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "app", "picture"))
