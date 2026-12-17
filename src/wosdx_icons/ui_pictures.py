# The retro pictures of the interface: pixel art in the style of the interface icons, with more
# room. The input devices of the status bar are seen from above the front, so that their top and
# their front side show. The warning is the warning of the message boxes. Each picture has a size
# in CSS pixels and a frame for each display scale: 1x, 1.5x and 2x.
import math

from . import brand
from .pixelart import WHITE, Canvas, Tone, disc, ellipse, hex_color, mix, polygon, rect, round_rect
from .ui_controls import DARK
from .ui_icons import AMBER, BANDS, BEIGE, BLUE, GREEN, RED, sphere

SCALES = (1, 1.5, 2)


def frames(width, height, draw):
    """The frames of a picture of width x height CSS pixels, from 1x to 2x."""
    out = []
    for scale in SCALES:
        c = Canvas(round(width * scale), round(height * scale))
        draw(c)
        out.append(c.image())
    return out


def size(c, small, medium, large):
    """The value for the 1x, 1.5x or 2x frame of a picture 16 CSS pixels high."""
    return {16: small, 24: medium, 32: large}[c.height]


# ---- The controller: an Xbox style gamepad. ----
GRAY = Tone(hex_color("#8C919B"), light=hex_color("#C9CDD4"), dark=hex_color("#656A73"),
            line=hex_color("#1A1C20"))
SIDE = Tone(hex_color("#5B6069"), light=hex_color("#5B6069"), dark=hex_color("#3F434A"),
            line=hex_color("#1A1C20"))
BUMPER = Tone(hex_color("#4B4F57"), light=hex_color("#7E848E"), dark=hex_color("#33363C"),
              line=hex_color("#121316"))
RUBBER = Tone(hex_color("#2E3137"), light=hex_color("#686E78"), dark=hex_color("#1C1E22"),
              line=hex_color("#0C0D0F"))
CAP = Tone(hex_color("#4A4E57"), light=hex_color("#959BA5"), dark=hex_color("#2C2F34"),
           line=RUBBER.line)
GUIDE = Tone(hex_color("#E9ECEF"), light=WHITE, dark=hex_color("#A9AEB6"), line=hex_color("#2A2D33"))


def body(bottom):
    """The outline of the controller in CSS pixels, clockwise from the top left. `bottom` is the
    edge between the grips: higher in the small frames, so that the grips show."""
    return [(2.4, 4.2), (5.0, 3.0), (9.2, 3.4), (14.8, 3.4), (19.0, 3.0), (21.6, 4.2), (23.1, 6.4),
            (23.8, 10.0), (23.9, 12.8), (23.2, 14.3), (21.5, 14.6), (19.9, 13.9),
            (18.2, bottom + 0.3), (15.6, bottom), (8.4, bottom), (5.8, bottom + 0.3), (4.1, 13.9),
            (2.5, 14.6), (0.8, 14.3), (0.1, 12.8), (0.2, 10.0), (0.9, 6.4)]


# Pixel positions in each frame: the left stick, the right stick, the D-pad, the center of A, B,
# X and Y with their distance from it, and the guide button. The parts keep at least one pixel of
# the body between them, also in the 1x frame.
GAMEPAD = {
    16: dict(bottom=11.0, left=(5, 6), right=(16, 9), pad=(9, 8), buttons=(19, 5), step=2,
             guide=(12, 4)),
    24: dict(bottom=12.0, left=(8.0, 8.4), right=(23.2, 14.2), pad=(14, 15), buttons=(28.0, 8.0),
             step=3.1, guide=(18, 5.6)),
    32: dict(bottom=12.4, left=(11, 11.5), right=(30.5, 19.5), pad=(18, 19), buttons=(37, 11),
             step=4, guide=(24, 7.5)),
}


def gamepad(c):
    """The controller: bumpers behind its top edge and its side under its face."""
    k = c.height / 16
    p = GAMEPAD[c.height]
    at = lambda points, dy=0: [(x * k, (y + dy) * k) for x, y in points]
    for x0, x1 in ((3.8, 8.6), (15.4, 20.2)):
        c.part(round_rect(round(x0 * k), round(1.2 * k), round(x1 * k) - 1, round(3.6 * k), 1),
               BUMPER)
    c.part(polygon(at(body(p["bottom"]), size(c, 1, 1.4, 1.5))), SIDE)
    c.part(polygon(at(body(p["bottom"]))), GRAY)
    # The sticks: a cap in a well. In the 1x frame, a dark ball.
    for x, y in (p["left"], p["right"]):
        if c.height == 16:
            c.part(round_rect(x - 2, y - 2, x + 1, y + 1, 1), RUBBER, outline=0)
            c.put({(x - 1, y - 2), (x - 2, y - 1)}, RUBBER.light)
        else:
            well, cap = size(c, 0, 2.6, 3.6), size(c, 0, 1.9, 2.6)
            c.part(disc(x, y, well), RUBBER, light=False)
            sphere(c, disc(x - 0.4, y - 0.4, cap), x - 0.4, y - 0.4, cap, CAP, glint=False)
    # The D-pad: a cross of arms `w` pixels wide that reach `r` pixels from its center.
    dx, dy = p["pad"]
    w, r = size(c, (1, 2), (2, 3), (3, 4))
    lo = -(w // 2)
    cross = rect(dx - r, dy + lo, dx + r + (w - 1) + lo, dy + lo + w - 1) | \
        rect(dx + lo, dy - r, dx + lo + w - 1, dy + r + (w - 1) + lo)
    c.part(cross, RUBBER, outline=size(c, 0, 4, 4))
    # A at the bottom, B at the right, X at the left and Y at the top.
    bx, by = p["buttons"]
    for (ox, oy), tone in (((0, 1), GREEN), ((1, 0), RED), ((-1, 0), BLUE), ((0, -1), AMBER)):
        x, y = bx + ox * p["step"], by + oy * p["step"]
        if c.height == 16:
            c.put({(x, y)}, tone.base)
        else:
            radius = size(c, 0, 1.4, 1.8)
            sphere(c, disc(x, y, radius), x, y, radius, tone, glint=False)
    gx, gy = p["guide"]
    if c.height == 16:
        c.put({(gx - 1, gy), (gx, gy)}, GUIDE.base)
    else:
        radius = size(c, 0, 1.4, 1.8)
        sphere(c, disc(gx, gy, radius), gx, gy, radius, GUIDE, glint=False)


# ---- The YuanCon: a silver box with a turntable and seven keys, as on the photo of the product. ----
SILVER = Tone(hex_color("#C9CDD3"), light=hex_color("#F2F4F6"), dark=hex_color("#A3A8B0"),
              line=hex_color("#3B3F46"))
FRONT = Tone(hex_color("#A2A7AF"), light=hex_color("#DDE0E4"), dark=hex_color("#80858D"),
             line=SILVER.line)
PLATTER = hex_color("#1E2024")
PLATTER_GLINT = hex_color("#4A4E56")
RIM = Tone(hex_color("#D5D8DD"), light=hex_color("#F4F5F7"), dark=hex_color("#8F949C"),
           line=hex_color("#2A2D33"))
LED = BANDS[0]
BED = Tone(hex_color("#5C6169"), light=hex_color("#7D838C"), dark=hex_color("#454950"),
           line=hex_color("#2A2D33"))
KEY_WHITE = Tone(hex_color("#F4F5F7"), light=WHITE, dark=hex_color("#B9BDC4"),
                 line=hex_color("#3B3F46"))
KEY_BLACK = Tone(hex_color("#34373E"), light=hex_color("#5E636C"), dark=hex_color("#17181B"),
                 line=hex_color("#0C0D0F"))
RAINBOW = (BANDS[0], hex_color("#5B8CFF"), brand.TEAL, brand.AMBER, BANDS[2])


def yuancon_shell(c, x0, x1, top, side, bottom):
    """The silver box of a YuanCon from column x0 to x1: its top face from row `top`, lit at the top
    and left edges and dark at the right edge, then its front side from row `side` to row `bottom`,
    lit at its first row and dark at its last row. All bounds are inclusive."""
    c.part(rect(x0, top, x1, bottom), SILVER, light=False, dark=False)
    face = rect(x0, top, x1, side - 1)
    c.put(face, SILVER.base)
    c.put({(x, y) for x, y in face if y == top or x == x0}, SILVER.light)
    c.put({(x, y) for x, y in face if x == x1}, SILVER.dark)
    front = rect(x0, side, x1, bottom)
    c.put(front, FRONT.base)
    c.put({(x, y) for x, y in front if y == side}, FRONT.light)
    c.put({(x, y) for x, y in front if y == bottom}, FRONT.dark)


def deck_rim(c, ring, cy):
    """The metal rim of a YuanCon turntable, lit above its center row cy."""
    c.put(ring, RIM.base)
    c.put({(x, y) for x, y in ring if y + 0.5 < cy}, RIM.light)


def rainbow(fraction):
    """The color of the YuanCon LED strip at `fraction` of its length, from 0 to 1."""
    t = fraction * (len(RAINBOW) - 1)
    i = min(int(t), len(RAINBOW) - 2)
    return mix(RAINBOW[i], RAINBOW[i + 1], t - i)

# Pixel layouts of each frame. top, front: the rows of the top face and of the front side.
# deck: the center and the radii of the turntable with its LED ring; rings: the widths of the
# LED ring and of the metal rim. buttons: the four function buttons (first x, y, width, height,
# step). strip: the LED strip (first x, last x, y), or None. keys: the first white key x, the key
# width, the step from key to key, and the rows of the black and of the white keys.
YUANCON = {
    16: dict(top=(1, 10), front=(11, 13), deck=(6.5, 5.7, 5.6, 4.7), rings=(1.0, 1.0),
             buttons=(15, 2, 2, 1, 4), strip=None, keys=(14, 3, 4, (4, 5), (7, 9))),
    24: dict(top=(1, 15), front=(16, 20), deck=(10.8, 8.4, 9.6, 7.0), rings=(1.2, 1.4),
             buttons=(24, 2, 3, 2, 6), strip=(24, 43, 5), keys=(23, 4, 6, (7, 9), (11, 14))),
    32: dict(top=(2, 20), front=(21, 27), deck=(15.4, 11.2, 13.2, 9.3), rings=(1.4, 2.0),
             buttons=(32, 3, 4, 3, 8), strip=(32, 59, 7), keys=(31, 6, 8, (9, 13), (15, 20))),
}


def yuancon(c):
    p = YUANCON[c.height]
    small = c.height == 16
    (t0, t1), (f0, f1) = p["top"], p["front"]
    assert f0 == t1 + 1, "the front side starts below the top face"
    yuancon_shell(c, 1, c.n - 2, t0, f0, f1)
    # The turntable at an angle: the LED ring, the metal rim, then the black platter with its
    # white center.
    cx, cy, rx, ry = p["deck"]
    led, rim = p["rings"]
    c.put(ellipse(cx, cy, rx, ry), LED)
    deck_rim(c, ellipse(cx, cy, rx - led, ry - led), cy)
    platter = ellipse(cx, cy, rx - led - rim, ry - led - rim * 0.8)
    c.put(platter, PLATTER)
    if small:
        c.put({(int(cx), int(cy))}, KEY_WHITE.base)
    else:
        c.put(ellipse(cx, cy, (rx - led - rim) * 0.32, (ry - led - rim) * 0.32), KEY_WHITE.base)
        c.put(ellipse(cx - rx * 0.3, cy - ry * 0.35, rx * 0.16, ry * 0.12) & platter, PLATTER_GLINT)
    # The key plate: its dark print, the function buttons, the LED strip, then three black keys
    # above four white keys.
    kx, kw, step, (b0, b1), (w0, w1) = p["keys"]
    bx, by, bw, bh, bstep = p["buttons"]
    c.part(round_rect(kx - 1, by - 1, kx + 3 * step + kw, w1 + 1, 1), BED, outline=0,
           light=not small, dark=False)
    outline = 0 if small else 4
    for i in range(4):
        x = bx + i * bstep
        c.part(rect(x, by, x + bw - 1, by + bh - 1), KEY_WHITE, outline=outline, light=False)
    if p["strip"]:
        x0, x1, y = p["strip"]
        for x in range(x0, x1 + 1):
            c.put({(x, y)}, rainbow((x - x0) / (x1 - x0)))
    # Each key shows its front side as its last row.
    for keys, (y0, y1), tone in ((range(3), (b0, b1), KEY_BLACK), (range(4), (w0, w1), KEY_WHITE)):
        for i in keys:
            x = kx + i * step + (step // 2 if tone is KEY_BLACK else 0)
            c.part(rect(x, y0, x + kw - 1, y1 - 1), tone, outline=outline)
            c.put(rect(x, y1, x + kw - 1, y1), tone.dark)


# ---- The keyboard and the mouse of a classic PC, in beige plastic. ----
BEIGE_SIDE = Tone(BEIGE.dark, light=BEIGE.dark, dark=mix(BEIGE.dark, BEIGE.line, 0.35),
                  line=BEIGE.line)
GROOVE = BEIGE.dark
WHEEL = Tone(DARK.base, light=DARK.light, dark=DARK.dark, line=BEIGE.line)
KEY_BED = mix(BEIGE.dark, BEIGE.line, 0.3)
# The keys of the 1x frame: dots in the color of the keys of the keyboard icon.
KEY_DOT = mix(BEIGE.dark, BEIGE.base, 0.25)
LED_OFF = BEIGE.dark


def rounded(x0, x1, y0, y1, top, bottom):
    """A rectangle with round corners: radius top at the top and bottom at the bottom. A pixel
    is in it when its center is."""
    out = set()
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            px, py = x + 0.5, y + 0.5
            if py < y0 + top:
                r, cy = top, y0 + top
            elif py > y1 + 1 - bottom:
                r, cy = bottom, y1 + 1 - bottom
            else:
                out.add((x, y))
                continue
            cx = min(max(px, x0 + r), x1 + 1 - r)
            if math.hypot(px - cx, py - cy) <= r:
                out.add((x, y))
    return out


def mouse(c, m, button=None):
    """A mouse seen from above the front, so that its side shows under its top face. In m: the
    top face spans x0..x1 and y0..y1, with round corners of radius top at the top and bottom at
    the bottom. The buttons end above row split, and side is the height of the side. wheel is the
    half width, the first row and the last row of the wheel about the middle column, and
    wheel_outline is 0 for a wheel with no outline. The pressed button ("left" or "right") or the
    wheel ("middle" or "wheel") is lit amber."""
    x0, x1, y0, y1, split = m["x0"], m["x1"], m["y0"], m["y1"], m["split"]
    mid = (x0 + x1) // 2
    top = rounded(x0, x1, y0, y1, m["top"], m["bottom"])
    c.part({(x, y + m["side"]) for x, y in top}, BEIGE_SIDE)
    c.part(top, BEIGE, dark=False)
    # The buttons: a groove between them and one under them.
    grooves = {(mid, y) for y in range(y0, split)} | {(x, split) for x in range(x0, x1 + 1)}
    c.put(grooves & top, GROOVE)
    if button in ("left", "right"):
        lit = {(x, y) for x, y in top if y < split and (x < mid if button == "left" else x > mid)}
        c.part(lit, AMBER, outline=0)
    half, first, last = m["wheel"]
    c.part(rect(mid - half, first, mid + half, last),
           AMBER if button in ("middle", "wheel") else WHEEL, outline=m.get("wheel_outline", 4))


def key_row(left, right, width, step, wide):
    """The columns of the keys of a row from column left to column right: keys of width columns
    with step - width columns between them. The first key is wider by wide columns, and the last
    key ends at column right."""
    keys = []
    x = left
    while x <= right:
        end = x + width - 1 + (wide if x == left else 0)
        if right - end < step:
            end = right
        keys.append((x, end))
        x = end + 1 + step - width
    return keys


# Pixel layouts of each frame. case: the first and the last column of the keyboard, the first and
# the last row of its top face, and the last row of its front side. keys: the first and the last
# column and the first row of the keys, the width and the height of a key, the step from key to
# key and from row to row, and the number of rows. A key of more than one row shows its front
# side as its last row. Each row starts with a wider key than the row above it, and the last row
# has the space bar in its middle. bed: True for keys on a dark bed, False for keys in dots.
# leds: the first column, the row and the width of the three lights above the keys, or None. The
# first light is on. mouse: the mouse at the right, as in mouse().
KEYBOARD = {
    16: dict(case=(1, 21, 3, 10, 12), keys=(3, 19, 5, (1, 1), (2, 2), 3), bed=False, leds=None,
             mouse=dict(x0=25, x1=29, y0=4, y1=10, top=2, bottom=2, split=6, side=2,
                        wheel=(0, 5, 5), wheel_outline=0)),
    24: dict(case=(1, 33, 4, 15, 18), keys=(3, 31, 7, (2, 2), (3, 2), 4), bed=True, leds=(24, 5, 2),
             mouse=dict(x0=39, x1=45, y0=5, y1=15, top=3, bottom=2.5, split=9, side=3,
                        wheel=(0, 6, 8))),
    32: dict(case=(1, 45, 6, 22, 25), keys=(4, 42, 9, (3, 3), (4, 3), 4), bed=True, leds=(35, 7, 2),
             mouse=dict(x0=51, x1=61, y0=7, y1=22, top=4, bottom=3, split=13, side=3,
                        wheel=(1, 9, 12))),
}


def keyboard(c):
    """The keyboard with the mouse at its right."""
    p = KEYBOARD[c.height]
    x0, x1, t0, t1, f1 = p["case"]
    c.part(rect(x0, t0, x1, f1), BEIGE, light=False, dark=False)
    top = rect(x0, t0, x1, t1)
    c.put(top, BEIGE.base)
    c.put({(x, y) for x, y in top if y == t0 or x == x0}, BEIGE.light)
    c.put({(x, y) for x, y in top if x == x1}, BEIGE.dark)
    front = rect(x0, t1 + 1, x1, f1)
    c.put(front, BEIGE_SIDE.base)
    c.put({(x, y) for x, y in front if y == f1}, BEIGE_SIDE.dark)
    left, right, first, (w, h), (step, row_step), rows = p["keys"]
    if p["bed"]:
        c.put(rect(left, first, right, first + (rows - 1) * row_step + h - 1), KEY_BED)
    for r in range(rows):
        y = first + r * row_step
        keys = key_row(left, right, w, step, r if r < rows - 1 else 0)
        if r == rows - 1:
            # The space bar takes the keys in the middle of the last row.
            a, b = len(keys) // 4 + 1, len(keys) - len(keys) // 4 - 2
            keys = keys[:a] + [(keys[a][0], keys[b][1])] + keys[b + 1:]
        for k0, k1 in keys:
            if p["bed"]:
                c.put(rect(k0, y, k1, y + h - 2), BEIGE.base)
                c.put(rect(k0, y + h - 1, k1, y + h - 1), BEIGE.dark)
            else:
                c.put(rect(k0, y, k1, y + h - 1), KEY_DOT)
    if p["leds"]:
        lx, ly, lw = p["leds"]
        for i, color in enumerate((GREEN.base, LED_OFF, LED_OFF)):
            x = lx + i * (lw + 1)
            c.put(rect(x, ly, x + lw - 1, ly), color)
    mouse(c, p["mouse"])


# ---- The warning: a yellow triangle with "!", as in the message boxes of classic Windows. ----
YELLOW = Tone(hex_color("#F9CF3C"), light=hex_color("#FFF3B0"), dark=hex_color("#D99A12"),
              line=hex_color("#5E3A06"))
YELLOW_TOP, YELLOW_BOTTOM = hex_color("#FFE57A"), hex_color("#F3B523")
MARK = hex_color("#1E1A14")


def warning(c):
    n = c.n
    k = n / 32
    triangle = polygon([(n / 2, 1.6 * k), (n - 1.2 * k, 29.2 * k), (1.2 * k, 29.2 * k)])
    first = min(y for _, y in triangle)
    last = max(y for _, y in triangle)
    base = sorted(x for x, y in triangle if y == last)
    triangle -= {(base[0], last), (base[-1], last)}  # Round the corners of the base.
    c.part(triangle, YELLOW)
    # Light from above: inside the edges, the fill goes from light at the top to dark at the base.
    inner = {(x, y) for x, y in triangle
             if all((x + dx, y + dy) in triangle for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for x, y in inner:
        c.put({(x, y)}, mix(YELLOW_TOP, YELLOW_BOTTOM, (y - first) / (last - first)))
    # The mark: a bar that narrows downward, and a dot.
    cx = n // 2
    bar_top, bar_bottom = round(0.30 * n), round(0.63 * n)
    wide, narrow = n // 8, n // 16
    bar = set()
    for y in range(bar_top, bar_bottom + 1):
        half = max(1, round((wide + (narrow - wide) * (y - bar_top) / (bar_bottom - bar_top)) / 2))
        bar |= {(x, y) for x in range(cx - half, cx + half)}
    dot_top = round(0.71 * n)
    dot = round_rect(cx - wide // 2, dot_top, cx + wide // 2 - 1, dot_top + wide - 1,
                     {32: 0, 48: 1, 64: 2}[n])
    c.put(bar | dot, MARK)


# The input devices of the status bar: (CSS width, CSS height, drawing).
DEVICES = {"gamepad": (24, 16, gamepad), "keyboard": (32, 16, keyboard), "yuancon": (32, 16, yuancon)}
# The pictures of 32 CSS pixels.
PICTURES = {"warning": (32, 32, warning)}
