# The retro YuanCon controls, in the style of the controller icons of ui_controls.py:
#
# - The turntable icons: the black platter with its white center and an amber arrow for each
#   turntable direction. Each icon is 24 CSS pixels: frames of 24, 36 and 48 pixels. The names
#   are the YuanCon controls of src/input/yuancon/protocol.ts in the core repository: positive
#   (forward, clockwise) and negative (reverse, counterclockwise).
# - The YuanCon picture, 136 x 64 CSS pixels: the turntable and the seven numbered keys, three
#   black keys above four white keys. The picture has layers: the controller, one lit key for each
#   key, and the arrow of each turntable direction. A layer has only the pixels that change, so
#   that the core repository can stack the layers of the keys that the player holds.
import math

from .pixelart import Canvas, Tone, disc, hex_color, mix, rect, round_rect
from .ui_controls import DARK, INK, MARK, MID, SIZES, glyph, pick, ring
from .ui_icons import AMBER
from .ui_pictures import BED, FRONT, KEY_BLACK, KEY_WHITE, LED, RAINBOW, RIM, SCALES, SILVER

# ---- Tones. ----
PLATTER = Tone(hex_color("#23262B"), light=hex_color("#5A5F68"), dark=hex_color("#17191C"),
               line=DARK.line)
GROOVE = hex_color("#30343A")
GLINT = hex_color("#454A53")
LABEL = Tone(INK, light=hex_color("#FFFFFF"), dark=hex_color("#B9BDC4"), line=DARK.line)
RIM_SIDE = Tone(RIM.dark, light=RIM.dark, dark=hex_color("#6B7078"), line=DARK.line)
LIT = AMBER


# ---- The arrow of a turntable direction. ----
def arc_arrow(cx, cy, r, w, half, clockwise, width, height):
    """A circle arrow about (cx, cy), as ring_arrow of ui_controls.py: clockwise, the arc runs
    from 60 degrees past the top around to the top, where its head points right, into the gap.
    Counterclockwise is its mirror image."""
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


# ---- The turntable icons. ----
def turntable(clockwise):
    def draw(c):
        n = c.n
        mid = MID[n]
        t = pick(n, 1, 2, 2)
        cx = cy = mid + 0.5
        r = mid - 0.6
        top = disc(cx, cy, r)
        c.part({(x, y + t) for x, y in top}, RIM_SIDE)
        c.part(top, PLATTER, light=False, dark=False)
        # The metal rim, lit at the top left, around the black platter. Grooves ring the record.
        platter = disc(cx, cy, r - pick(n, 1, 1.6, 2))
        rim = top - platter
        c.put(rim, RIM.base)
        c.put({(x, y) for x, y in rim if x + y < 2 * mid}, RIM.light)
        c.put({(x, y) for x, y in rim if x + y > 2 * mid + 2}, RIM.dark)
        for radius in pick(n, (), (12.6,), (12.2, 16.6)):
            c.put(ring(n, radius, 1.0, lambda a: True) & platter, GROOVE)
        # The white center, then the arrow between the center and the edge.
        label = disc(cx, cy, pick(n, 2.9, 4.6, 6.8))
        c.part(label, LABEL, outline=0)
        c.put(arc_arrow(cx, cy, *pick(n, (6.0, 1.0, 2), (9.0, 2.0, 3), (12.0, 2.4, 4)),
                        clockwise, n, n), MARK)
    return draw


CONTROLS = {"positive": turntable(True), "negative": turntable(False)}


def draw(name, n):
    c = Canvas(n)
    CONTROLS[name](c)
    return c.image()


# ---- The YuanCon picture. ----
# The layout in CSS pixels; even values stay whole at 1.5x. The right and bottom edges are
# excluded.
# BODY: left, top, right, the first row of the front side, bottom.
# DECK: the center of the turntable, then the radii of the LED ring, the metal rim, the platter
#   and the white center.
# PLATE: the key plate. BUTTONS: the function buttons: first x, y, width, height, step.
# STRIP: the LED strip: first x, last x, y. KEY: the key width and the step from one white key to
#   the next. ROWS: the black keys, then the white keys: top face, front side, bottom.
# TURN: the arrow of a turntable direction: radius, width and head size.
WIDTH, HEIGHT = 136, 64
BODY = (2, 2, 134, 54, 62)
DECK = (30, 28, 23.0, 21.4, 19.6, 6.6)
PLATE = (58, 4, 128, 52)
BUTTONS = (62, 6, 10, 4, 16)
STRIP = (62, 124, 12)
KEY = (14, 16)
ROWS = ((16, 30, 32), (34, 48, 50))
TURN = (12.8, 2.0, 4)

# The digits of the keys: 1x (1 pixel strokes), 1.5x and 2x (2 pixel strokes).
DIGITS = {
    "1": ("""
        ..X..
        .XX..
        ..X..
        ..X..
        ..X..
        ..X..
        .XXX.
    """, """
        ...XX..
        ..XXX..
        .XXXX..
        ...XX..
        ...XX..
        ...XX..
        ...XX..
        ...XX..
        .XXXXXX
        .XXXXXX
    """, """
        ....XX....
        ...XXX....
        ..XXXX....
        ....XX....
        ....XX....
        ....XX....
        ....XX....
        ....XX....
        ....XX....
        ....XX....
        ....XX....
        ....XX....
        ..XXXXXX..
        ..XXXXXX..
    """),
    "2": ("""
        .XXX.
        X...X
        ....X
        ...X.
        ..X..
        .X...
        XXXXX
    """, """
        .XXXXX.
        XX...XX
        .....XX
        .....XX
        ....XX.
        ...XX..
        ..XX...
        .XX....
        XXXXXXX
        XXXXXXX
    """, """
        ..XXXXXX..
        .XXXXXXXX.
        XX......XX
        XX......XX
        ........XX
        .......XX.
        ......XX..
        .....XX...
        ....XX....
        ...XX.....
        ..XX......
        .XX.......
        XXXXXXXXXX
        XXXXXXXXXX
    """),
    "3": ("""
        XXXX.
        ....X
        ....X
        .XXX.
        ....X
        ....X
        XXXX.
    """, """
        XXXXXX.
        XXXXXXX
        .....XX
        .....XX
        ..XXXX.
        ..XXXX.
        .....XX
        .....XX
        XXXXXXX
        XXXXXX.
    """, """
        XXXXXXXX..
        XXXXXXXXX.
        ........XX
        ........XX
        ........XX
        ........XX
        ..XXXXXXX.
        ..XXXXXXX.
        ........XX
        ........XX
        ........XX
        ........XX
        XXXXXXXXX.
        XXXXXXXX..
    """),
    "4": ("""
        ...X.
        ..XX.
        .X.X.
        X..X.
        XXXXX
        ...X.
        ...X.
    """, """
        ....XX.
        ...XXX.
        ..XXXX.
        .XX.XX.
        XX..XX.
        XXXXXXX
        XXXXXXX
        ....XX.
        ....XX.
        ....XX.
    """, """
        ......XX..
        .....XXX..
        ....XXXX..
        ...XX.XX..
        ..XX..XX..
        .XX...XX..
        XX....XX..
        XX....XX..
        XXXXXXXXXX
        XXXXXXXXXX
        ......XX..
        ......XX..
        ......XX..
        ......XX..
    """),
    "5": ("""
        XXXXX
        X....
        XXXX.
        ....X
        ....X
        X...X
        .XXX.
    """, """
        XXXXXXX
        XXXXXXX
        XX.....
        XXXXXX.
        XXXXXXX
        .....XX
        .....XX
        XX...XX
        XXXXXXX
        .XXXXX.
    """, """
        XXXXXXXXXX
        XXXXXXXXXX
        XX........
        XX........
        XXXXXXXX..
        XXXXXXXXX.
        ........XX
        ........XX
        ........XX
        ........XX
        XX......XX
        XX......XX
        .XXXXXXXX.
        ..XXXXXX..
    """),
    "6": ("""
        ..XX.
        .X...
        X....
        XXXX.
        X...X
        X...X
        .XXX.
    """, """
        ..XXXX.
        .XXXXX.
        XX.....
        XXXXXX.
        XXXXXXX
        XX...XX
        XX...XX
        XX...XX
        XXXXXXX
        .XXXXX.
    """, """
        ....XXXX..
        ...XXXXX..
        ..XX......
        .XX.......
        XX........
        XXXXXXXX..
        XXXXXXXXX.
        XX......XX
        XX......XX
        XX......XX
        XX......XX
        XX......XX
        .XXXXXXXX.
        ..XXXXXX..
    """),
    "7": ("""
        XXXXX
        ....X
        ...X.
        ..X..
        ..X..
        .X...
        .X...
    """, """
        XXXXXXX
        XXXXXXX
        .....XX
        ....XX.
        ....XX.
        ...XX..
        ...XX..
        ..XX...
        ..XX...
        ..XX...
    """, """
        XXXXXXXXXX
        XXXXXXXXXX
        ........XX
        ........XX
        .......XX.
        ......XX..
        ......XX..
        .....XX...
        .....XX...
        ....XX....
        ....XX....
        ...XX.....
        ...XX.....
        ...XX.....
    """),
}


def keys():
    """Each key from left to right, the key of bit 0 first: its x, its row and its tone."""
    width, step = KEY
    out = []
    for bit in range(7):
        black = bit % 2 == 1
        x = BUTTONS[0] + (bit // 2) * step + (step // 2 if black else 0)
        out.append((x, ROWS[0] if black else ROWS[1], KEY_BLACK if black else KEY_WHITE))
    return out


def yuancon(c, scale, lit=frozenset(), turn=None):
    """The YuanCon with the keys of the bits in `lit` lit, and the arrow of a turntable direction
    if `turn` is positive or negative."""
    def s(v):
        return round(v * scale)

    def box(x0, y0, x1, y1):
        """The pixels of a box from (x0, y0) to (x1, y1), right and bottom edges excluded."""
        return rect(s(x0), s(y0), s(x1) - 1, s(y1) - 1)

    left, top, right, side, bottom = BODY
    body = box(left, top, right, bottom)
    c.part(body, SILVER, light=False, dark=False)
    face = box(left, top, right, side)
    c.put(face, SILVER.base)
    c.put({(x, y) for x, y in face if y == s(top) or x == s(left)}, SILVER.light)
    c.put({(x, y) for x, y in face if x == s(right) - 1}, SILVER.dark)
    front = box(left, side, right, bottom)
    c.put(front, FRONT.base)
    c.put({(x, y) for x, y in front if y == s(side)}, FRONT.light)
    c.put({(x, y) for x, y in front if y == s(bottom) - 1}, FRONT.dark)

    # The turntable: the LED ring, the metal rim, the black platter and its white center.
    cx, cy, led, rim, platter, label = DECK
    cx, cy = cx * scale, cy * scale
    c.put(disc(cx, cy, led * scale), LED)
    ring_px = disc(cx, cy, rim * scale)
    c.put(ring_px, RIM.base)
    c.put({(x, y) for x, y in ring_px if y + 0.5 < cy}, RIM.light)
    record = disc(cx, cy, platter * scale)
    c.put(record, PLATTER.base)
    for radius in (9.4, 12.8, 16.2):
        c.put(disc(cx, cy, radius * scale + 0.5) - disc(cx, cy, radius * scale - 0.5), GROOVE)
    shine = {(x, y) for x, y in record - disc(cx, cy, platter * scale - max(1, s(1)))
             if x + 0.5 - cx < 0 and y + 0.5 - cy < 0}
    c.put(shine, GLINT)
    center = disc(cx, cy, label * scale)
    c.put(center, LABEL.base)
    c.put({(x, y) for x, y in center if (x + 1, y + 1) not in center}, LABEL.dark)
    c.put(disc(cx, cy, max(0.8, 0.9 * scale)), RIM.dark)
    if turn:
        radius, width, half = TURN
        c.put(arc_arrow(cx, cy, radius * scale, width * scale, round(half * scale),
                        turn == "positive", c.n, c.height), MARK)

    # The key plate: the function buttons, the LED strip, then the keys.
    x0, y0, x1, y1 = PLATE
    c.part(round_rect(s(x0), s(y0), s(x1) - 1, s(y1) - 1, s(1)), BED, outline=0, dark=False)
    bx, by, bw, bh, bstep = BUTTONS
    for i in range(4):
        x = bx + i * bstep
        c.part(box(x, by, x + bw, by + bh), KEY_WHITE, light=False)
    sx0, sx1, sy = STRIP
    for x in range(s(sx0), s(sx1)):
        u = (x - s(sx0)) / (s(sx1) - 1 - s(sx0)) * (len(RAINBOW) - 1)
        i = min(int(u), len(RAINBOW) - 2)
        c.put(rect(x, s(sy), x, s(sy) + max(1, s(1)) - 1), mix(RAINBOW[i], RAINBOW[i + 1], u - i))
    width = KEY[0]
    for bit, (x, (y_top, y_side, y_bottom), tone) in enumerate(keys()):
        on = bit in lit
        tone = LIT if on else tone
        key = box(x, y_top, x + width, y_bottom)
        c.part(key, tone, dark=False)
        c.put(box(x, y_side, x + width, y_bottom), tone.dark)
        c.put({(px, py) for px, py in box(x, y_top, x + width, y_side) if px == s(x + width) - 1
               or py == s(y_side) - 1}, mix(tone.base, tone.dark, 0.5))
        ink = LIT.line if on else (INK if tone is KEY_BLACK else KEY_WHITE.line)
        art = DIGITS[str(bit + 1)]
        # The digit, centered on the top face by its pixels.
        digit = glyph(art, {1: 24, 1.5: 36, 2: 48}[scale], 0, 0)
        xs, ys = [px for px, _ in digit], [py for _, py in digit]
        ox = round((s(x) + s(x + width) - min(xs) - max(xs) - 1) / 2)
        oy = round((s(y_top) + s(y_side) - min(ys) - max(ys) - 1) / 2)
        c.put({(px + ox, py + oy) for px, py in digit}, ink)


def picture(scale, lit=frozenset(), turn=None):
    c = Canvas(round(WIDTH * scale), round(HEIGHT * scale))
    yuancon(c, scale, lit, turn)
    return c


def change(base, other):
    """A layer with the pixels of `other` that differ from `base`."""
    layer = Canvas(base.n, base.height)
    layer.px = {p: color for p, color in other.px.items() if base.px.get(p) != color}
    return layer.image()


def layers():
    """The frames of each layer of the YuanCon picture, by layer name, from 1x to 2x."""
    out = {}
    for scale in SCALES:
        base = picture(scale)
        out.setdefault("yuancon", []).append(base.image())
        for bit in range(7):
            out.setdefault(f"yuancon-key{bit}", []).append(change(base, picture(scale, {bit})))
        for turn in ("positive", "negative"):
            out.setdefault(f"yuancon-{turn}", []).append(
                change(base, picture(scale, turn=turn)))
    return out
