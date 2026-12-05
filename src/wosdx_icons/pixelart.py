# Pixel art for the retro interface icons. Each size of an icon is drawn on its own pixel grid,
# one part at a time from back to front. A part is a set of pixels with a tone. The canvas draws
# a dark outline around the part, then fills it, then gives it a light edge at the top and left
# and a dark edge at the bottom and right: the light comes from the top left, as on the classic
# theme's bevels.
import math

from PIL import Image

WHITE = (0xFF, 0xFF, 0xFF)
BLACK = (0x00, 0x00, 0x00)


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def hex_color(text):
    text = text.lstrip("#")
    return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))


class Tone:
    """The four colors of a part: base fill, light edge, dark edge and outline."""

    def __init__(self, base, light=None, dark=None, line=None):
        self.base = base
        self.light = light or mix(base, WHITE, 0.5)
        self.dark = dark or mix(base, BLACK, 0.28)
        self.line = line or mix(base, BLACK, 0.68)


# ---- Pixel sets. Coordinates are pixel columns and rows; (0, 0) is the top-left pixel. ----
def rect(x0, y0, x1, y1):
    """The pixels from (x0, y0) to (x1, y1), both included."""
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def ellipse(cx, cy, rx, ry):
    """The pixels whose centers are inside the ellipse. Centers are at half pixels."""
    return {(x, y) for x in range(math.floor(cx - rx) - 1, math.ceil(cx + rx) + 1)
            for y in range(math.floor(cy - ry) - 1, math.ceil(cy + ry) + 1)
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0}


def disc(cx, cy, r):
    return ellipse(cx, cy, r, r)


def polygon(points):
    """The pixels whose centers are inside the polygon (even-odd rule)."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    out = set()
    for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
        for x in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
            px, py, inside = x + 0.5, y + 0.5, False
            for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
                if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
                    inside = not inside
            if inside:
                out.add((x, y))
    return out


def line(x0, y0, x1, y1):
    """A one-pixel line from (x0, y0) to (x1, y1) (Bresenham)."""
    out, dx, dy = set(), abs(x1 - x0), -abs(y1 - y0)
    sx, sy, err = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1), dx + dy
    while True:
        out.add((x0, y0))
        if (x0, y0) == (x1, y1):
            return out
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def thick(pixels, width):
    """Widen a set of pixels to the right and down."""
    return {(x + i, y + j) for x, y in pixels for i in range(width) for j in range(width)}


def triangle_right(x0, cy, half):
    """A triangle that points right, with 45 degree sides: half + 1 columns, 2 * half + 1 rows."""
    return {(x0 + i, y) for i in range(half + 1) for y in range(cy - half + i, cy + half - i + 1)}


def triangle_up(cx, y0, half):
    """A triangle that points up, with 45 degree sides: 2 * half + 1 columns, half + 1 rows."""
    return {(x, y0 + i) for i in range(half + 1) for x in range(cx - i, cx + i + 1)}


def round_rect(x0, y0, x1, y1, cut=1):
    """A rectangle without `cut` pixels at each corner, on the diagonal."""
    out = rect(x0, y0, x1, y1)
    for i in range(cut):
        for j in range(cut - i):
            out -= {(x0 + i, y0 + j), (x1 - i, y0 + j), (x0 + i, y1 - j), (x1 - i, y1 - j)}
    return out


def mirror_x(pixels, n):
    return {(n - 1 - x, y) for x, y in pixels}


NEIGHBORS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
NEIGHBORS_8 = NEIGHBORS_4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


class Canvas:
    """A grid of width x height pixels. n is the width, which is also the size of a square icon."""

    def __init__(self, width, height=None):
        self.n = width
        self.height = height or width
        self.px = {}

    def inside(self, p):
        return 0 <= p[0] < self.n and 0 <= p[1] < self.height

    def put(self, pixels, color):
        for p in pixels:
            if self.inside(p):
                self.px[p] = color

    def part(self, pixels, tone, outline=4, light=True, dark=True):
        """Draw a part. outline: 4 or 8 for the neighbors that the outline covers, or 0."""
        pixels = set(pixels)
        if outline:
            steps = NEIGHBORS_8 if outline == 8 else NEIGHBORS_4
            ring = {(x + dx, y + dy) for x, y in pixels for dx, dy in steps} - pixels
            self.put(ring, tone.line)
        self.put(pixels, tone.base)
        if light:
            self.put({(x, y) for x, y in pixels
                      if (x - 1, y) not in pixels or (x, y - 1) not in pixels}, tone.light)
        if dark:
            self.put({(x, y) for x, y in pixels
                      if (x + 1, y) not in pixels or (x, y + 1) not in pixels}, tone.dark)

    def image(self):
        img = Image.new("RGBA", (self.n, self.height), (0, 0, 0, 0))
        for (x, y), color in self.px.items():
            img.putpixel((x, y), color + (255,))
        return img
