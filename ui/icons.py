# The retro interface icons. Each function draws one icon of the core repository, named as in
# src/ui/AppIcon.vue there, at 16, 24 and 32 pixels: the 1x, 1.5x and 2x frames of a 16 CSS pixel
# icon. The colors are those of the app icon (app/brand.py) and of the timeline bands in the core
# repository (src/ui/palette.ts).
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))
import brand  # noqa: E402
from pixelart import (BLACK, WHITE, Canvas, Tone, disc, ellipse, hex_color, line, mix, polygon,  # noqa: E402
                      rect, round_rect, thick, triangle_right)

SIZES = (16, 24, 32)

RED = Tone(hex_color("#E0412F"), light=hex_color("#FF9C87"), dark=hex_color("#A8261A"),
           line=hex_color("#5C1209"))
GREEN = Tone(hex_color("#3DB04B"), light=hex_color("#A6E89A"), dark=hex_color("#23803A"),
             line=hex_color("#0E4A1C"))
BLUE = Tone(hex_color("#3B74D4"), light=hex_color("#9CC2F7"), dark=hex_color("#24509C"),
            line=hex_color("#0E2758"))
BEIGE = Tone(hex_color("#ECE6D8"), light=WHITE, dark=hex_color("#ABA391"), line=hex_color("#4E4A40"))
PLASTIC = Tone(hex_color("#555A64"), light=hex_color("#868D99"), dark=hex_color("#363A41"),
               line=hex_color("#141619"))
SCREEN = Tone(brand.NAVY, light=brand.NAVY, dark=brand.NAVY, line=hex_color("#0A0E14"))
AMBER = Tone(brand.AMBER, light=hex_color("#FFE3A6"), dark=hex_color("#C98A2A"),
             line=hex_color("#5E3A06"))
GLASS = Tone(hex_color("#D3EEF5"), light=WHITE, dark=hex_color("#9CCAD8"), line=hex_color("#25404A"))
HANDLE = Tone(hex_color("#4A3A2C"), light=hex_color("#8A6E52"), dark=hex_color("#2E2319"),
              line=hex_color("#120D08"))
TEAL = brand.TEAL
BANDS = (hex_color("#9A7DE3"), hex_color("#5FD394"), hex_color("#F07FAD"))  # low, mid, high


def pick(n, small, medium, large):
    return {16: small, 24: medium, 32: large}[n]


def sphere(c, pixels, cx, cy, r, tone, glint=True):
    """Fill a round part with banded light from the top left, and draw its outline."""
    c.part(pixels, tone, light=False, dark=False)
    lx, ly, lz = -0.55, -0.6, 0.58
    for x, y in pixels:
        nx, ny = (x + 0.5 - cx) / r, (y + 0.5 - cy) / r
        nz = math.sqrt(max(0.0, 1 - nx * nx - ny * ny))
        light = nx * lx + ny * ly + nz * lz
        if light < 0.05:
            c.put({(x, y)}, tone.dark)
        elif light > 0.86 and glint:
            c.put({(x, y)}, mix(tone.light, WHITE, 0.6))
        elif light > 0.62:
            c.put({(x, y)}, tone.light)


def record(c):
    n = c.n
    cx = cy = n / 2
    r = pick(n, 5, 7.5, 10)
    sphere(c, disc(cx, cy, r), cx, cy, r, RED)


def play(c):
    n = c.n
    x0, half = pick(n, (6, 5), (9, 8), (12, 10))
    c.part(triangle_right(x0, n // 2, half), GREEN)


def pause(c):
    n = c.n
    for bar in pick(n, ((4, 3, 6, 12), (10, 3, 12, 12)),
                    ((6, 5, 9, 19), (15, 5, 18, 19)),
                    ((8, 6, 12, 25), (19, 6, 23, 25))):
        c.part(rect(*bar), BLUE)


def stop(c):
    n = c.n
    a, b = pick(n, (4, 11), (6, 17), (8, 23))
    c.part(rect(a, a, b, b), BLUE)


def globe(c):
    n = c.n
    cx = cy = n / 2
    r = pick(n, 6, 9, 12)
    ball = disc(cx, cy, r)
    sphere(c, ball, cx, cy, r, BLUE, glint=False)
    s = n / 16
    land = (
        [(3.2, 4.4), (6.4, 3.0), (8.0, 4.6), (6.6, 6.4), (7.6, 8.4), (6.6, 11.8), (5.0, 12.6),
         (4.6, 9.6), (3.0, 7.6)],
        [(9.6, 3.6), (12.4, 4.6), (13.6, 7.6), (12.6, 9.6), (10.8, 8.6), (9.6, 6.4)],
        [(10.4, 11.0), (12.6, 10.6), (11.8, 12.8)],
    )
    green = Tone(GREEN.base, light=GREEN.light, dark=GREEN.dark, line=GREEN.dark)
    for shape in land:
        pixels = polygon([(x * s, y * s) for x, y in shape]) & ball
        c.part(pixels, green, outline=0, light=True, dark=True)
    glint = pick(n, {(5, 4)}, {(7, 6), (8, 6), (7, 7)}, {(9, 8), (10, 8), (9, 9), (10, 9)})
    c.put(glint & ball, mix(BLUE.light, WHITE, 0.5))


def keyboard(c):
    n = c.n
    x0, y0, x1, y1 = pick(n, (1, 5, 14, 11), (1, 7, 22, 17), (1, 9, 30, 23))
    c.part(round_rect(x0, y0, x1, y1, 1), BEIGE)
    key = mix(BEIGE.dark, BEIGE.base, 0.25)
    # Rows of keys: (first column, last column, row, key width, key height, step), then the space bar.
    rows, space = pick(
        n,
        (((3, 11, 7, 1, 1, 2), (4, 10, 9, 1, 1, 2)), (5, 10, 10, 1)),
        (((3, 18, 9, 2, 1, 3), (4, 19, 11, 2, 1, 3), (3, 18, 13, 2, 1, 3)), (7, 16, 15, 1)),
        (((4, 25, 11, 2, 2, 3), (5, 26, 14, 2, 2, 3), (4, 25, 17, 2, 2, 3)), (10, 21, 20, 2)),
    )
    for first, last, y, w, h, step in rows:
        for x in range(first, last + 1, step):
            c.put(rect(x, y, x + w - 1, y + h - 1), key)
    sx0, sx1, sy, sh = space
    c.put(rect(sx0, sy, sx1, sy + sh - 1), key)


def gamepad(c):
    n = c.n
    s = n / 16
    body = polygon([(x * s, y * s) for x, y in [(3, 5), (13, 5), (15, 11), (14, 13), (11, 13),
                                                (10, 10.5), (6, 10.5), (5, 13), (2, 13),
                                                (1, 11)]])
    grey = Tone(hex_color("#7C818C"), light=hex_color("#AEB3BC"), dark=hex_color("#555A63"),
                line=hex_color("#1A1C20"))
    c.part(body, grey)
    pad = hex_color("#1F2126")
    px, py = pick(n, (4, 7), (6, 10), (8, 14))
    arm = pick(n, 1, 1, 2)
    w = pick(n, 1, 2, 2)
    c.put(rect(px - arm, py, px + w - 1 + arm, py + w - 1) | rect(px, py - arm, px + w - 1,
                                                                 py + w - 1 + arm), pad)
    bx, by = pick(n, (11, 7), (16, 10), (22, 14))
    d = pick(n, 1, 2, 3)
    for (dx, dy), color in (((0, -1), BANDS[2]), ((1, 0), hex_color("#5B8CFF")),
                            ((0, 1), BANDS[1]), ((-1, 0), brand.AMBER)):
        c.put(rect(bx + dx * d, by + dy * d, bx + dx * d + w - 1, by + dy * d + w - 1), color)


def wave(c):
    """The audio of a track: a cassette."""
    n = c.n
    x0, y0, x1, y1 = pick(n, (1, 3, 14, 12), (1, 5, 22, 18), (1, 6, 30, 25))
    c.part(round_rect(x0, y0, x1, y1, 1), PLASTIC)
    lx0, ly0, lx1, ly1 = pick(n, (3, 4, 12, 8), (4, 7, 19, 13), (5, 8, 26, 17))
    label = Tone(BEIGE.base, light=WHITE, dark=BEIGE.dark, line=PLASTIC.line)
    c.part(rect(lx0, ly0, lx1, ly1), label, outline=0)
    if n > 16:
        c.put(rect(lx0 + 1, ly0 + 1, lx1 - 1, ly0 + 1), TEAL)
    wx0, wy0, wx1, wy1 = pick(n, (5, 6, 10, 7), (7, 9, 16, 11), (9, 11, 22, 14))
    c.put(rect(wx0, wy0, wx1, wy1), brand.NAVY)
    hub = pick(n, 1, 2, 2)
    for hx in (wx0 + pick(n, 0, 1, 1), wx1 - hub + 1 - pick(n, 0, 1, 1)):
        c.put(rect(hx, wy0 + (wy1 - wy0 + 1 - hub) // 2, hx + hub - 1,
                   wy0 + (wy1 - wy0 + 1 - hub) // 2 + hub - 1), WHITE)
    tx0, ty0, tx1, ty1 = pick(n, (4, 10, 11, 12), (6, 15, 17, 18), (8, 20, 23, 25))
    c.part(polygon([(tx0, ty1 + 1), (tx0 + 1, ty0), (tx1, ty0), (tx1 + 1, ty1 + 1)]),
           Tone(mix(PLASTIC.base, WHITE, 0.15), light=PLASTIC.light, dark=PLASTIC.dark,
                line=PLASTIC.line), outline=0)


def cuts(c):
    """Slice markers on a waveform screen, as on the screen of the app icon."""
    n = c.n
    x0, y0, x1, y1 = pick(n, (1, 5, 14, 13), (1, 8, 22, 20), (1, 10, 30, 28))
    c.part(rect(x0, y0, x1, y1), SCREEN, light=False, dark=False)
    mid = (y0 + y1) // 2
    # Bars: (first column, bar width, step, heights). Heights are odd, so each bar is symmetric.
    first, w, step, heights = pick(
        n,
        (2, 1, 2, (3, 5, 7, 5, 7, 3)),
        (3, 1, 2, (3, 5, 9, 7, 5, 9, 11, 7, 5, 3)),
        (3, 2, 3, (5, 9, 13, 11, 7, 13, 15, 9, 5)),
    )
    for i, h in enumerate(heights):
        x = first + i * step
        c.put(rect(x, mid - h // 2, x + w - 1, mid + h // 2), TEAL)
    head = pick(n, 1, 2, 2)
    top = pick(n, 2, 2, 3)
    for mx in pick(n, (5, 11), (8, 16), (11, 20)):
        flag = {(mx + dx, top + dy) for dy in range(head + 1) for dx in range(-head + dy, head - dy + 1)}
        c.part(flag, AMBER, light=False, dark=False)
        c.put(rect(mx, top + head + 1, mx, y1), brand.AMBER)


def detect(c):
    """A magnifier over the three detection bands."""
    n = c.n
    hx0, hy0, hx1, hy1 = pick(n, (10, 10, 14, 14), (15, 15, 21, 21), (20, 20, 28, 28))
    width = pick(n, 2, 3, 4)
    c.part(thick(line(hx0, hy0, hx1 - width + 1, hy1 - width + 1), width), HANDLE)
    cx = cy = pick(n, 6.5, 9.5, 12.5)
    r = pick(n, 4.5, 6.5, 9)
    rim = Tone(hex_color("#8C939E"), light=hex_color("#D5DAE1"), dark=hex_color("#5C626C"),
               line=hex_color("#1A1C20"))
    c.part(disc(cx, cy, r + pick(n, 0.9, 1.2, 1.6)), rim, light=False, dark=False)
    sphere(c, disc(cx, cy, r + pick(n, 0.9, 1.2, 1.6)) - disc(cx, cy, r), cx, cy, r + 1, rim,
           glint=False)
    glass = disc(cx, cy, r)
    c.part(glass, GLASS, outline=0, light=False, dark=False)
    base = math.floor(cy + r * 0.55)
    w = pick(n, 1, 2, 2)
    for i, (h, color) in enumerate(zip(pick(n, (4, 6, 3), (6, 9, 5), (8, 12, 6)), BANDS)):
        x = math.floor(cx) - pick(n, 2, 4, 5) + i * (w + pick(n, 1, 1, 2))
        bar = rect(x, base - h + 1, x + w - 1, base) & glass
        c.put(bar, color)
    glint = pick(n, {(4, 4), (5, 3)}, {(5, 6), (6, 5), (7, 4)}, {(7, 8), (8, 7), (9, 6), (7, 7)})
    c.put(glint & glass, WHITE)


def output(c):
    """A tray with an arrow that goes out of it."""
    n = c.n
    tx0, ty0, tx1, ty1 = pick(n, (1, 9, 14, 14), (1, 14, 22, 21), (2, 18, 29, 28))
    wall = pick(n, 2, 3, 3)
    tray = rect(tx0, ty0, tx1, ty1) - rect(tx0 + wall, ty0, tx1 - wall, ty1 - wall)
    c.part(tray, BEIGE)
    half = pick(n, 4, 6, 8)
    shaft = pick(n, 1, 2, 3)
    top = pick(n, 1, 1, 1)
    cx = n // 2
    head = {(x, top + i) for i in range(half) for x in range(cx - 1 - i, cx + i + 1)}
    stem_y1 = pick(n, 10, 16, 22)
    stem = rect(cx - shaft, top + half, cx + shaft - 1, stem_y1)
    c.part(head | stem, GREEN)


def notes(c):
    """Two beamed eighth notes."""
    n = c.n
    s = n / 16
    heads = [ellipse(4.6 * s, 12.4 * s, 2.6 * s, 1.9 * s), ellipse(11.6 * s, 10.9 * s, 2.6 * s, 1.9 * s)]
    sw = pick(n, 1, 2, 2)
    stems = rect(round(6.4 * s), round(3.4 * s), round(6.4 * s) + sw - 1, round(12.0 * s)) | \
        rect(round(13.4 * s), round(1.9 * s), round(13.4 * s) + sw - 1, round(10.5 * s))
    beam = polygon([(6.4 * s, 2.6 * s), (13.4 * s + sw, 1.1 * s), (13.4 * s + sw, 3.6 * s),
                    (6.4 * s, 5.1 * s)])
    c.part(heads[0] | heads[1] | stems | beam, BLUE)


def bitmap(art, x0, y0):
    """The pixels of each character of a drawing in text, with its top-left pixel at (x0, y0).
    A dot is an empty pixel."""
    out = {}
    for y, row in enumerate(art.strip().split()):
        for x, char in enumerate(row):
            if char != ".":
                out.setdefault(char, set()).add((x0 + x, y0 + y))
    return out


# The arrow of the pointer: X is the outline, W the fill. The 32 pixel arrow is the arrow of
# the classic Windows pointer.
HELP_ARROW = {
    16: """
        X......
        XX.....
        XWX....
        XWWX...
        XWWWX..
        XWWWWX.
        XWWWWWX
        XWWWXXX
        XWXWWX.
        XX.XWWX
        X...XX.
    """,
    24: """
        X........
        XX.......
        XWX......
        XWWX.....
        XWWWX....
        XWWWWX...
        XWWWWWX..
        XWWWWWWX.
        XWWWWXXXX
        XWWXWWX..
        XWXXWWX..
        XX..XWWX.
        X...XWWX.
        .....XX..
    """,
    32: """
        X...........
        XX..........
        XWX.........
        XWWX........
        XWWWX.......
        XWWWWX......
        XWWWWWX.....
        XWWWWWWX....
        XWWWWWWWX...
        XWWWWWWWWX..
        XWWWWWWWWWX.
        XWWWWWWXXXXX
        XWWWXWWX....
        XWWXXWWX....
        XWX..XWWX...
        XX...XWWX...
        X.....XWWX..
        ......XWWX..
        .......XX...
    """,
}
HELP_MARK = {
    16: """
        XX.
        ..X
        .X.
        ...
        .X.
    """,
    24: """
        .XXX.
        X...X
        ....X
        ...X.
        ..X..
        .....
        ..X..
    """,
    32: """
        .XXXX.
        XX..XX
        XX..XX
        ....XX
        ...XX.
        ..XX..
        ..XX..
        ......
        ..XX..
        ..XX..
    """,
}


def help_pointer(c):
    """Context help, as the "What's This?" pointer of classic Windows: the arrow and a question
    mark on a blue ball."""
    n = c.n
    cx, cy, r = pick(n, (11.5, 4.5, 3.5), (17.5, 7.5, 5.6), (23, 10, 8.2))
    c.part(disc(cx, cy, r), BLUE)
    c.put(bitmap(HELP_MARK[n], *pick(n, (10, 2), (15, 4), (20, 5)))["X"], WHITE)
    arrow = bitmap(HELP_ARROW[n], *pick(n, (0, 5), (1, 9), (1, 12)))
    c.put(arrow["X"], BLACK)
    c.put(arrow["W"], WHITE)


ICONS = {
    "record": record,
    "play": play,
    "pause": pause,
    "stop": stop,
    "globe": globe,
    "keyboard": keyboard,
    "gamepad": gamepad,
    "wave": wave,
    "cuts": cuts,
    "detect": detect,
    "output": output,
    "notes": notes,
    "help": help_pointer,
}


def draw(name, n):
    c = Canvas(n)
    ICONS[name](c)
    return c.image()
