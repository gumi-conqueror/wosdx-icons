# The retro controller icons: each button and stick motion of an Xbox style controller, drawn as
# the real part seen from above the front, so that its side shows under its top. Each icon is 24
# CSS pixels: frames of 24, 36 and 48 pixels for the 1x, 1.5x and 2x display scales. The names are
# the control ids of src/input/gamepad.ts in the core repository.
#
# The marks of a motion are amber: the chevrons of a stick push, the arrow of a stick rotation, the
# ring of a stick click and the arrow of a pressed D-pad arm. A stick push has one chevron for a
# light push, two for a hard push and three for a long push, as the labels ↑, ⇈ and ⋘ of the core
# repository. The marks are on the stick cap, around the L or R of the stick.
import math

from .pixelart import Canvas, Tone, disc, hex_color, polygon, rect, triangle_up
from .ui_icons import AMBER, BLUE, GREEN, RED, bitmap, sphere

SIZES = (24, 36, 48)


def pick(n, small, medium, large):
    return {24: small, 36: medium, 48: large}[n]


def scale2x(pixels):
    """Double a pixel set with the Scale2x rule, which rounds its corners and diagonals."""
    xs, ys = [x for x, _ in pixels], [y for _, y in pixels]
    out = set()
    for y in range(min(ys) - 1, max(ys) + 2):
        for x in range(min(xs) - 1, max(xs) + 2):
            p = (x, y) in pixels
            a, b = (x, y - 1) in pixels, (x + 1, y) in pixels
            c, d = (x - 1, y) in pixels, (x, y + 1) in pixels
            subs = (a if c == a and c != d and a != b else p,
                    b if a == b and a != c and b != d else p,
                    c if d == c and d != b and c != a else p,
                    d if b == d and b != a and d != c else p)
            for (i, j), on in zip(((0, 0), (1, 0), (0, 1), (1, 1)), subs):
                if on:
                    out.add((2 * x + i, 2 * y + j))
    return out


def glyph(arts, n, x, y):
    """The pixels of a glyph with its top-left pixel at (x, y). arts has the 1x, 1.5x and 2x
    drawings; without a 2x drawing, the 2x glyph is the 1x glyph doubled with Scale2x."""
    if n == 48 and len(arts) < 3:
        return {(x + gx, y + gy) for gx, gy in scale2x(bitmap(arts[0], 0, 0)["X"])}
    return bitmap(arts[SIZES.index(n)], x, y)["X"]


def glyph_size(arts, n):
    pixels = glyph(arts, n, 0, 0)
    return max(x for x, _ in pixels) + 1, max(y for _, y in pixels) + 1


def centered(arts, n, cx, cy):
    """A glyph centered on the pixel center (cx, cy), which may be a half pixel."""
    w, h = glyph_size(arts, n)
    return glyph(arts, n, round(cx - w / 2), round(cy - h / 2))


# ---- Glyphs. X is a pixel of the glyph. ----
LETTERS = {
    "A": ("""
        ..XXX..
        .XXXXX.
        XX...XX
        XX...XX
        XX...XX
        XXXXXXX
        XXXXXXX
        XX...XX
        XX...XX
    """, """
        ...XXX...
        ..XXXXX..
        .XXX.XXX.
        XXX...XXX
        XXX...XXX
        XXX...XXX
        XXX...XXX
        XXXXXXXXX
        XXXXXXXXX
        XXX...XXX
        XXX...XXX
        XXX...XXX
        XXX...XXX
    """, """
        ....XXXX....
        ...XXXXXX...
        ..XXXXXXXX..
        .XXXX..XXXX.
        XXXX....XXXX
        XXXX....XXXX
        XXXX....XXXX
        XXXX....XXXX
        XXXX....XXXX
        XXXX....XXXX
        XXXXXXXXXXXX
        XXXXXXXXXXXX
        XXXXXXXXXXXX
        XXXX....XXXX
        XXXX....XXXX
        XXXX....XXXX
        XXXX....XXXX
        XXXX....XXXX
    """),
    "B": ("""
        XXXXXX.
        XXXXXXX
        XX...XX
        XXXXXX.
        XXXXXXX
        XX...XX
        XX...XX
        XXXXXXX
        XXXXXX.
    """, """
        XXXXXXX..
        XXXXXXXX.
        XXX...XXX
        XXX...XXX
        XXXXXXXX.
        XXXXXXX..
        XXXXXXXX.
        XXX...XXX
        XXX...XXX
        XXX...XXX
        XXX...XXX
        XXXXXXXXX
        XXXXXXXX.
    """, """
        XXXXXXXXXX..
        XXXXXXXXXXX.
        XXXXXXXXXXXX
        XXXX....XXXX
        XXXX....XXXX
        XXXX...XXXX.
        XXXXXXXXXXX.
        XXXXXXXXXX..
        XXXXXXXXXXX.
        XXXX...XXXXX
        XXXX....XXXX
        XXXX....XXXX
        XXXX....XXXX
        XXXX....XXXX
        XXXX...XXXXX
        XXXXXXXXXXXX
        XXXXXXXXXXX.
        XXXXXXXXXX..
    """),
    "X": ("""
        XX...XX
        XX...XX
        .XX.XX.
        ..XXX..
        ..XXX..
        ..XXX..
        .XX.XX.
        XX...XX
        XX...XX
    """, """
        XXX...XXX
        XXX...XXX
        .XXX.XXX.
        .XXX.XXX.
        ..XXXXX..
        ...XXX...
        ...XXX...
        ...XXX...
        ..XXXXX..
        .XXX.XXX.
        .XXX.XXX.
        XXX...XXX
        XXX...XXX
    """, """
        XXXX....XXXX
        XXXX....XXXX
        .XXXX..XXXX.
        .XXXX..XXXX.
        ..XXXXXXXX..
        ..XXXXXXXX..
        ...XXXXXX...
        ...XXXXXX...
        ....XXXX....
        ....XXXX....
        ...XXXXXX...
        ...XXXXXX...
        ..XXXXXXXX..
        ..XXXXXXXX..
        .XXXX..XXXX.
        .XXXX..XXXX.
        XXXX....XXXX
        XXXX....XXXX
    """),
    "Y": ("""
        XX...XX
        XX...XX
        .XX.XX.
        ..XXX..
        ..XXX..
        ..XXX..
        ..XXX..
        ..XXX..
        ..XXX..
    """, """
        XXX...XXX
        XXX...XXX
        XXX...XXX
        .XXX.XXX.
        ..XXXXX..
        ...XXX...
        ...XXX...
        ...XXX...
        ...XXX...
        ...XXX...
        ...XXX...
        ...XXX...
        ...XXX...
    """, """
        XXXX....XXXX
        XXXX....XXXX
        .XXXX..XXXX.
        .XXXX..XXXX.
        ..XXXXXXXX..
        ..XXXXXXXX..
        ...XXXXXX...
        ...XXXXXX...
        ....XXXX....
        ....XXXX....
        ....XXXX....
        ....XXXX....
        ....XXXX....
        ....XXXX....
        ....XXXX....
        ....XXXX....
        ....XXXX....
        ....XXXX....
    """),
}
# The small letters of the bumpers, the triggers and the sticks.
SMALL = {
    "L": ("""
        X..
        X..
        X..
        X..
        XXX
    """, """
        XX...
        XX...
        XX...
        XX...
        XX...
        XX...
        XXXXX
        XXXXX
    """, """
        XX....
        XX....
        XX....
        XX....
        XX....
        XX....
        XX....
        XX....
        XXXXXX
        XXXXXX
    """),
    "R": ("""
        XX.
        X.X
        XX.
        X.X
        X.X
    """, """
        XXXX.
        XX.XX
        XX.XX
        XXXX.
        XX.XX
        XX.XX
        XX.XX
        XX.XX
    """, """
        XXXXX.
        XXXXXX
        XX..XX
        XX..XX
        XXXXXX
        XXXXX.
        XX.XX.
        XX..XX
        XX..XX
        XX..XX
    """),
    "B": ("""
        XX.
        X.X
        XX.
        X.X
        XX.
    """, """
        XXXX.
        XX.XX
        XX.XX
        XXXX.
        XX.XX
        XX.XX
        XX.XX
        XXXX.
    """, """
        XXXXX.
        XXXXXX
        XX..XX
        XX..XX
        XXXXX.
        XXXXXX
        XX..XX
        XX..XX
        XXXXXX
        XXXXX.
    """),
    "T": ("""
        XXX
        .X.
        .X.
        .X.
        .X.
    """, """
        XXXXXX
        XXXXXX
        ..XX..
        ..XX..
        ..XX..
        ..XX..
        ..XX..
        ..XX..
    """, """
        XXXXXX
        XXXXXX
        ..XX..
        ..XX..
        ..XX..
        ..XX..
        ..XX..
        ..XX..
        ..XX..
        ..XX..
    """),
}


def label(text, n, cx, cy):
    """Small letters side by side, centered on (cx, cy), one pixel apart (two at 2x)."""
    gap = pick(n, 1, 1, 2)
    widths = [glyph_size(SMALL[ch], n)[0] for ch in text]
    height = glyph_size(SMALL[text[0]], n)[1]
    x = round(cx - (sum(widths) + gap * (len(text) - 1)) / 2)
    y = round(cy - height / 2)
    out = set()
    for ch, w in zip(text, widths):
        out |= glyph(SMALL[ch], n, x, y)
        x += w + gap
    return out


# ---- Tones. ----
DARK = Tone(hex_color("#474C55"), light=hex_color("#8E949E"), dark=hex_color("#2E3137"),
            line=hex_color("#101114"))
DARK_SIDE = Tone(hex_color("#272A2F"), light=hex_color("#272A2F"), dark=hex_color("#1A1C1F"),
                 line=DARK.line)
DISH = hex_color("#33363D")
DISH_SHADE = hex_color("#22252A")
DISH_GLOW = hex_color("#585D67")
INK = hex_color("#F1F3F5")
MARK = AMBER.base
FACE = {"a": GREEN, "b": RED, "x": BLUE, "y": AMBER}


def side_tone(tone):
    return Tone(tone.dark, light=tone.dark, dark=tone.line, line=tone.line)


# ---- The face buttons: a colored dome with its letter. ----
def face(name):
    def draw(c):
        n = c.n
        tone = FACE[name]
        t = pick(n, 1, 2, 2)
        cx, cy, r = n / 2, (n - t) / 2, pick(n, 10.3, 15.3, 20.7)
        c.part(disc(cx, cy + t, r), side_tone(tone))
        sphere(c, disc(cx, cy, r), cx, cy, r, tone)
        letter = centered(LETTERS[name.upper()], n, cx, cy)
        c.part(letter, Tone(INK, light=INK, dark=INK, line=tone.line), light=False, dark=False)
    return draw


# ---- The bumpers and the triggers: dark parts with their label. ----
def bumper(name):
    def draw(c):
        n, k = c.n, c.n / 24
        t = pick(n, 1, 2, 3)
        # The outer end of a bumper is rounder: LB is the left bumper. The top edge is level,
        # so that it has no step at any size.
        pts = [(1.2, 10.6), (2.4, 7.6), (5.0, 5.6), (19.6, 5.6), (21.7, 6.4), (22.8, 8.6),
               (22.8, 16.4), (1.2, 16.4)]
        if name == "rb":
            pts = [(24 - x, y) for x, y in pts]
        top = polygon([(x * k, y * k) for x, y in pts])
        c.part({(x, y + t) for x, y in top}, DARK_SIDE)
        c.part(top, DARK)
        ys = [y for _, y in top]
        middle = (min(ys) + max(ys) + 1) / 2 + pick(n, 0, 0.5, 0.5)
        c.put(label(name.upper(), n, n / 2, middle), INK)
    return draw


def trigger(name):
    def draw(c):
        n, k = c.n, c.n / 24
        t = pick(n, 1, 2, 3)
        # A paddle: straight sides and a half ellipse on top. The pixel centers decide, so
        # that the edges are clean at each size.
        cx, a, yc, b = 12 * k, 6.8 * k, 9 * k, 8 * k
        top = {(x, y) for x in range(n) for y in range(n - t - 1)
               if ((x + 0.5 - cx) / a) ** 2 + (max(0.0, yc - y - 0.5) / b) ** 2 <= 1}
        c.part({(x, y + t) for x, y in top}, DARK_SIDE)
        c.part(top, DARK)
        c.put(label(name.upper(), n, n / 2, n * 0.56), INK)
    return draw


# ---- View and Menu: small dark buttons with their symbol. ----
VIEW = ("""
    XXXXX...
    X...X...
    X..XXXXX
    X..X...X
    XXXX...X
    ...X...X
    ...XXXXX
""", """
    XXXXXXXX...
    XXXXXXXX...
    XX....XX...
    XX.XXXXXXXX
    XX.XXXXXXXX
    XXXXX....XX
    XXXXX....XX
    ...XX....XX
    ...XXXXXXXX
    ...XXXXXXXX
""", """
    XXXXXXXXXX....
    XXXXXXXXXX....
    XX......XX....
    XX......XX....
    XX..XXXXXXXXXX
    XX..XXXXXXXXXX
    XXXXXX......XX
    XXXXXX......XX
    ....XX......XX
    ....XX......XX
    ....XXXXXXXXXX
    ....XXXXXXXXXX
""")
MENU = ("""
    XXXXXXX
    .......
    XXXXXXX
    .......
    XXXXXXX
""", """
    XXXXXXXXXX
    XXXXXXXXXX
    ..........
    ..........
    XXXXXXXXXX
    XXXXXXXXXX
    ..........
    ..........
    XXXXXXXXXX
    XXXXXXXXXX
""")


def small_button(name):
    def draw(c):
        n = c.n
        t = pick(n, 1, 2, 2)
        cx, cy, r = n / 2, (n - t) / 2, pick(n, 8.3, 12.3, 16.7)
        c.part(disc(cx, cy + t, r), DARK_SIDE)
        soft = Tone(DARK.base, light=hex_color("#5E636D"), dark=DARK.dark, line=DARK.line)
        sphere(c, disc(cx, cy, r), cx, cy, r, soft, glint=False)
        c.put(centered(VIEW if name == "view" else MENU, n, cx, cy), INK)
    return draw


# ---- The D-pad and the sticks: round or cross-shaped parts about a center pixel. ----
# MID: the center pixel of the top face. The top face spans MID - REACH to MID + REACH, so that
# its outline and its side fit in the icon.
MID = {24: 11, 36: 16, 48: 22}


def turn(pixels, direction, n):
    """Turn pixels drawn for `up` to another direction, about the center pixel."""
    m = 2 * MID[n]
    if direction == "up":
        return set(pixels)
    if direction == "down":
        return {(x, m - y) for x, y in pixels}
    if direction == "left":
        return {(y, x) for x, y in pixels}
    return {(m - y, x) for x, y in pixels}


def dpad(direction):
    def draw(c):
        n = c.n
        mid = MID[n]
        reach = mid - 1
        half_w, t = pick(n, (3, 1), (5, 2), (6, 2))
        cross = (rect(mid - reach, mid - half_w, mid + reach, mid + half_w)
                 | rect(mid - half_w, mid - reach, mid + half_w, mid + reach))
        c.part({(x, y + t) for x, y in cross}, DARK_SIDE)
        c.part(cross, DARK)
        # The pressed arm: one shade lower, without its light edge.
        arm = turn(rect(mid - half_w, mid - reach, mid + half_w, mid - half_w - 1), direction, n)
        c.put(arm, DARK.dark)
        head = pick(n, 2, 3, 4)
        tip = mid - reach + pick(n, 2, 3, 4)
        c.put(turn(triangle_up(mid, tip, head), direction, n), MARK)
        # The center: a shallow dimple.
        if n > 24:
            c.put(disc(mid + 0.5, mid + 0.5, pick(n, 0, 2.2, 3.2)), DARK.dark)
    return draw


# The chevrons of each frame: half width, stroke (two CSS pixels) and the step from one chevron
# to the next. A chevron is 2 * half + 1 pixels wide and half + stroke pixels deep.
CHEVRON = {24: (3, 2, 3), 36: (4, 3, 4), 48: (5, 4, 5)}


def chevron_depth(count, n):
    half, stroke, step = CHEVRON[n]
    return (count - 1) * step + half + stroke


def chevrons(count, n, first):
    """`count` chevrons that point up, with the tip of the first one on row `first`."""
    half, stroke, step = CHEVRON[n]
    mid = MID[n]
    out = set()
    for i in range(count):
        tip = first + i * step
        for j in range(half + 1):
            for s in range(stroke):
                out |= {(mid - j, tip + j + s), (mid + j, tip + j + s)}
    return out


def ring(n, r, w, keep):
    """The pixels at distance r (width w) from the center, at the angles that keep() accepts:
    degrees clockwise from the top."""
    c = MID[n] + 0.5
    out = set()
    for x in range(n):
        for y in range(n):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            angle = math.degrees(math.atan2(dx, -dy)) % 360
            if abs(math.hypot(dx, dy) - r) <= w / 2 and keep(angle):
                out.add((x, y))
    return out


def arc_arrow(cx, cy, r, w, half, clockwise, width, height):
    """A circle arrow about (cx, cy) on a width x height canvas: radius r, stroke w and a head of
    half + 1 columns. Clockwise, the arc runs from 60 degrees past the top around to the top, where
    its head points right, into the gap. Counterclockwise is its mirror image."""
    out = set()
    for x in range(width):
        for y in range(height):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            angle = math.degrees(math.atan2(dx, -dy)) % 360
            if abs(math.hypot(dx, dy) - r) <= w / 2 and angle >= 60:
                out.add((x, y))
    top = math.floor(cy - r)  # The middle row of the arc at the top.
    head_x = math.floor(cx - 0.5) - 1
    out |= {(head_x + i, y) for i in range(half + 1)
            for y in range(top - half + i, top + half - i + 1)}
    if not clockwise:
        out = {(round(2 * cx) - 1 - x, y) for x, y in out}
    return out


def ring_arrow(clockwise, n):
    """The circle arrow around the center of an n pixel icon: radius, stroke and head of its
    frame size."""
    center = MID[n] + 0.5
    r, w, half = pick(n, (6.0, 1.0, 2), (9.0, 2.0, 3), (12.0, 2.4, 4))
    return arc_arrow(center, center, r, w, half, clockwise, n, n)


def stick(name, motion=None, direction=None):
    def draw(c):
        n = c.n
        mid = MID[n]
        t = pick(n, 1, 2, 2)
        rim = pick(n, 1, 2, 3)
        r = mid - 0.6
        cx = cy = mid + 0.5
        cap = disc(cx, cy, r)
        c.part({(x, y + t) for x, y in cap}, DARK_SIDE)
        c.part(cap, DARK, light=False, dark=False)
        # The rim: lit at the top left. The hollow top: shaded at the top left, lit at the
        # bottom right.
        dish = disc(cx, cy, r - rim)
        c.put({(x, y) for x, y in cap - dish if x + y < 2 * mid}, DARK.light)
        if n > 24:
            grip = ring(n, r - rim / 2, rim - 0.6, lambda a: (a + 15) % 30 < pick(n, 0, 7, 6))
            c.put(grip & (cap - dish), DARK.dark)
        c.put(dish, DISH)
        edge = {(x, y) for x, y in dish if any((x + dx, y + dy) not in dish
                                                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        c.put({(x, y) for x, y in edge if x + y < 2 * mid - 1}, DISH_SHADE)
        c.put({(x, y) for x, y in edge if x + y > 2 * mid + 1}, DISH_GLOW)
        letter = name[0].upper()
        lw, lh = glyph_size(SMALL[letter], n)
        lx, ly = mid - (lw - 1) // 2, mid - (lh - 1) // 2
        if motion in ("light", "hard", "long"):
            # The chevrons, a gap and the letter: one group, centered on the cap along the
            # direction of the push. The chevrons are on the side of the push.
            count = {"light": 1, "hard": 2, "long": 3}[motion]
            along = lh if direction in ("up", "down") else lw
            depth, gap = chevron_depth(count, n), pick(n, 1, 2, 2)
            first = mid - (depth + gap + along - 1) // 2
            c.put(turn(chevrons(count, n, first), direction, n), MARK)
            near = first + depth + gap  # The first row of the letter, for a push up.
            if direction == "up":
                ly = near
            elif direction == "down":
                ly = 2 * mid - (near + lh - 1)
            elif direction == "left":
                lx = near
            else:
                lx = 2 * mid - (near + lw - 1)
        elif motion == "click":
            radius, width = pick(n, (6.0, 1.0), (9.0, 1.6), (12.0, 2.2))
            c.put(ring(n, radius, width, lambda a: a % 45 < 30), MARK)
        elif motion == "rotate":
            c.put(ring_arrow(direction == "clockwise", n), MARK)
        c.put(glyph(SMALL[letter], n, lx, ly), INK)
    return draw


CONTROLS = {
    "a": face("a"), "b": face("b"), "x": face("x"), "y": face("y"),
    "lb": bumper("lb"), "rb": bumper("rb"), "lt": trigger("lt"), "rt": trigger("rt"),
    "view": small_button("view"), "menu": small_button("menu"),
    "ls": stick("ls", "click"), "rs": stick("rs", "click"),
    **{f"dpad-{d}": dpad(d) for d in ("up", "down", "left", "right")},
    **{f"{s}-{d}": stick(s, "light", d)
       for s in ("ls", "rs") for d in ("up", "down", "left", "right")},
    **{f"{s}-{d}-hard": stick(s, "hard", d)
       for s in ("ls", "rs") for d in ("up", "down", "left", "right")},
    **{f"{s}-{d}-long": stick(s, "long", d) for s in ("ls", "rs") for d in ("left", "right")},
    "ls-counterclockwise": stick("ls", "rotate", "counterclockwise"),
    "ls-clockwise": stick("ls", "rotate", "clockwise"),
}


def draw(name, n):
    c = Canvas(n)
    CONTROLS[name](c)
    return c.image()
