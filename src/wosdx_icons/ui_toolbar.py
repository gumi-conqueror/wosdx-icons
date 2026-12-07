# The retro icons of the toolbar commands of the core repository (src/toolbars/ToolbarButton.vue
# there): editing, slice markers, marker links and view options. Each function draws one icon at
# 16, 24 and 32 pixels, as in ui_icons.py, with the same tones. The parts look as on the timeline
# of the core repository (src/timeline/render.ts): a slice marker is a line with a round head, and
# the playhead is a line with a head that points down. A marker is amber, as on the screen of the
# app icon.
import math

from .pixelart import BLACK, WHITE, Canvas, Tone, disc, hex_color, line, mirror_x, polygon, rect, thick
from .ui_icons import AMBER, BEIGE, BLUE, GREEN, HANDLE, PLASTIC, RED, SCREEN, TEAL, pick, sphere

STEEL = Tone(hex_color("#8C939E"), light=hex_color("#D5DAE1"), dark=hex_color("#5C626C"),
             line=hex_color("#1A1C20"))
PAPER = Tone(hex_color("#F8F7F3"), light=WHITE, dark=hex_color("#B4B0A5"), line=hex_color("#4E4A40"))
INK = hex_color("#7C8AA5")  # The lines of text on paper.


# ---- Parts that several icons use ----
def pin_parts(n, x, top, bottom):
    """The head and the line of a slice marker, and the center and radius of the head. x is the
    left column of the line, `top` the first row of the head."""
    width = pick(n, 1, 2, 2)
    r = pick(n, 1.3, 2.0, 2.9)
    cx = x + width / 2
    cy = top + pick(n, 1.5, 2, 3)
    head = disc(cx, cy, r)
    stem = rect(x, max(y for _, y in head) + 1, x + width - 1, bottom)
    return head, stem, cx, cy, r


def marker(c, x, top, bottom, tone=AMBER):
    """A slice marker: a line with a round head."""
    head, stem, cx, cy, r = pin_parts(c.n, x, top, bottom)
    c.part(head | stem, tone, light=False, dark=False)
    sphere(c, head, cx, cy, r, tone, glint=c.n > 16, outline=0)
    if c.n > 16:
        c.part(stem, tone, outline=0)


def playhead(c, x, top, bottom, tone=RED):
    """The playhead: a line with a head that points down. x is the left column of the line."""
    n = c.n
    head, width = pick(n, (2, 1), (3, 2), (4, 2))
    flag = {(cx, top + dy) for dy in range(head + 1)
            for cx in range(x - (head - dy), x + width + (head - dy))}
    stem = rect(x, top + head + 1, x + width - 1, bottom)
    c.part(flag | stem, tone, dark=width > 1)
    if width == 1:
        # A line of one pixel has no room for a bevel.
        c.put(stem, tone.base)


def head_left(x, y0, y1, depth):
    """An arrowhead that points left. The tip is the rows y0 to y1 at column x; each of the
    `depth` columns to the right is one row longer at each end."""
    return {(x + i, y) for i in range(depth) for y in range(y0 - i, y1 + i + 1)}


def arrow_left(x, y0, y1, depth, end):
    """An arrow that points left: the head at column x, and the shaft (rows y0 to y1) to `end`."""
    return head_left(x, y0, y1, depth) | rect(x + depth, y0, end, y1)


def capsule(ax, ay, bx, by, r):
    """The pixels whose centers are at most r from the segment from (ax, ay) to (bx, by)."""
    out = set()
    dx, dy = bx - ax, by - ay
    length = dx * dx + dy * dy
    for x in range(math.floor(min(ax, bx) - r) - 1, math.ceil(max(ax, bx) + r) + 1):
        for y in range(math.floor(min(ay, by) - r) - 1, math.ceil(max(ay, by) + r) + 1):
            px, py = x + 0.5, y + 0.5
            t = 0.0 if length == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length))
            qx, qy = ax + t * dx, ay + t * dy
            if (px - qx) ** 2 + (py - qy) ** 2 <= r * r:
                out.add((x, y))
    return out


def chain_link(ax, ay, bx, by, outer, inner):
    """One link of a chain: a ring around the segment from (ax, ay) to (bx, by)."""
    return capsule(ax, ay, bx, by, outer) - capsule(ax, ay, bx, by, inner)


def dashes(x0, y0, x1, y1, length):
    """The border of a rectangle as two sets of pixels: the dark and the light dashes."""
    border = rect(x0, y0, x1, y1) - rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    dark = {(x, y) for x, y in border if ((x + y) // length) % 2 == 0}
    return dark, border - dark


def cross(x0, y0, size, width):
    """An X in the square of `size` pixels at (x0, y0), with strokes `width` pixels wide."""
    last = size - width
    return (thick(line(x0, y0, x0 + last, y0 + last), width)
            | thick(line(x0 + last, y0, x0, y0 + last), width))


def plus(x0, y0, size, width):
    """A plus sign in the square of `size` pixels at (x0, y0), with arms `width` pixels wide."""
    a = x0 + (size - width) // 2
    b = y0 + (size - width) // 2
    return rect(a, y0, a + width - 1, y0 + size - 1) | rect(x0, b, x0 + size - 1, b + width - 1)


# ---- Edit ----
def undo_pixels(n):
    """A hooked arrow: the head points left at the top, and the shaft turns down on the right."""
    width = pick(n, 2, 3, 4)
    cx, cy, outer = pick(n, (9, 9, 5), (13.5, 13.5, 7.5), (18, 18, 10))
    ring = {(x, y) for x, y in disc(cx, cy, outer) - disc(cx, cy, outer - width) if x + 0.5 >= cx}
    top = round(cy - outer)
    bottom = round(cy + outer) - 1
    tip, depth, tail = pick(n, (1, 4, 6), (1, 6, 9), (2, 7, 12))
    edge = math.ceil(cx) - 1
    shaft = arrow_left(tip, top, top + width - 1, depth, edge)
    return ring | shaft | rect(tail, bottom - width + 1, edge, bottom)


def undo(c):
    c.part(undo_pixels(c.n), BLUE)


def redo(c):
    c.part(mirror_x(undo_pixels(c.n), c.n), BLUE)


def scissors(c):
    """Two steel blades that cross, on red handles."""
    n = c.n
    s = n / 16
    if n == 16:
        # Lines of one pixel: a blade of two pixels would hide the crossing.
        for blade in (line(5, 8, 11, 1), line(10, 8, 4, 1)):
            c.part(blade, STEEL, light=False, dark=False)
    else:
        # Each blade: the base above a handle, and the tip at the top on the other side. A blade is
        # wide at the pivot and narrow at the tip.
        for base, tip in (((4.2, 10.2), (12.6, 0.6)), ((11.8, 10.2), (3.4, 0.6))):
            bx, by = base[0] * s, base[1] * s
            tx, ty = tip[0] * s, tip[1] * s
            nx, ny = (ty - by), -(tx - bx)
            norm = math.hypot(nx, ny)
            half = pick(n, 0.9, 1.3, 1.7)
            nx, ny = nx / norm * half, ny / norm * half
            c.part(polygon([(bx - nx, by - ny), (bx + nx, by + ny), (tx, ty)]), STEEL)
        pivot = pick(n, None, {(11, 9), (12, 9)}, {(15, 12), (16, 12), (15, 13), (16, 13)})
        c.put(pivot, STEEL.line)
    outer, inner = pick(n, (3.0, 1.3), (4.4, 2.0), (5.8, 2.6))
    for cx in (4 * s, 12 * s):
        cy = pick(n, 12, 18.5, 25)
        c.part(disc(cx, cy, outer) - disc(cx, cy, inner), RED)


def text_lines(c, x0, y0, x1, y1):
    """Lines of text on a sheet of paper, inside the rectangle from (x0, y0) to (x1, y1)."""
    n = c.n
    step, height = pick(n, (2, 1), (3, 1), (3, 2))
    for i, y in enumerate(range(y0, y1 + 1 - (height - 1), step)):
        # The last line of a paragraph is shorter.
        end = x1 - (pick(n, 2, 3, 4) if i % 3 == 2 else 0)
        c.put(rect(x0, y, end, y + height - 1), INK)


def copy(c):
    """Two sheets of paper, one in front of the other."""
    n = c.n
    back, front = pick(n, ((1, 1, 9, 10), (6, 5, 14, 14)),
                       ((1, 1, 13, 15), (9, 7, 22, 22)),
                       ((2, 2, 18, 20), (12, 10, 29, 29)))
    margin = pick(n, 2, 3, 4)
    for x0, y0, x1, y1 in (back, front):
        c.part(rect(x0, y0, x1, y1), PAPER)
        text_lines(c, x0 + margin, y0 + margin, x1 - margin, y1 - margin)


def clipboard(c):
    """A brown clipboard with a sheet of paper and a steel clip."""
    n = c.n
    board, sheet, clip = pick(n, ((2, 2, 13, 14), (4, 5, 11, 12), (5, 1, 10, 3)),
                              ((3, 3, 20, 22), (6, 8, 17, 19), (8, 1, 15, 5)),
                              ((4, 4, 27, 29), (8, 10, 23, 26), (10, 1, 21, 6)))
    c.part(rect(*board), HANDLE)
    c.part(rect(*sheet), PAPER, outline=0)
    margin = pick(n, 1, 2, 3)
    x0, y0, x1, y1 = sheet
    text_lines(c, x0 + margin, y0 + margin, x1 - margin, y1 - margin)
    c.part(rect(*clip), STEEL)


def marquee(c):
    """A dashed selection frame with amber markers in it. The blue in the frame is a dither, as
    the classic theme shades a pressed toolbar button: the gray picture of a disabled button
    then still shows the markers."""
    n = c.n
    x0, y0, x1, y1 = pick(n, (1, 1, 14, 14), (1, 1, 22, 22), (1, 1, 30, 30))
    dark, light = dashes(x0, y0, x1, y1, pick(n, 1, 2, 2))
    c.put({(x, y) for x, y in rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1) if (x + y) % 2 == 0},
          BLUE.base)
    c.put(dark, BLACK)
    c.put(light, WHITE)
    for mx in pick(n, (4, 10), (6, 11, 16), (7, 14, 21)):
        # No outline: three markers with outlines would fill the frame.
        head, stem, *_ = pin_parts(n, mx, y0 + pick(n, 2, 3, 4), y1 - pick(n, 2, 3, 4))
        c.put(head | stem, AMBER.base)
        c.put({(x, y) for x, y in head if (x - 1, y) not in head or (x, y - 1) not in head},
              AMBER.light)


def deselect(c):
    """A dashed selection frame with a steel X in it, and nothing else."""
    n = c.n
    x0, y0, x1, y1 = pick(n, (1, 1, 14, 14), (1, 1, 22, 22), (1, 1, 30, 30))
    dark, light = dashes(x0, y0, x1, y1, pick(n, 1, 2, 2))
    c.put(dark, BLACK)
    c.put(light, WHITE)
    size, width, at = pick(n, (6, 1, 5), (10, 2, 7), (12, 3, 10))
    c.part(cross(at, at, size, width), STEEL, light=width > 1, dark=width > 1)


# ---- Slice markers ----
def add_marker(c):
    """A slice marker and a green plus sign."""
    n = c.n
    x, size, width, at = pick(n, (4, 6, 2, 8), (6, 9, 3, 13), (8, 12, 4, 17))
    marker(c, x, 1, n - 2)
    c.part(plus(at, at, size, width), GREEN)


def remove_marker(c):
    """A slice marker and a red X."""
    n = c.n
    x, size, width, at = pick(n, (4, 6, 2, 8), (6, 9, 3, 13), (8, 12, 4, 17))
    marker(c, x, 1, n - 2)
    c.part(cross(at, at, size, width), RED)


def quantize(c):
    """Slice markers that stand on the ticks of a ruler."""
    n = c.n
    rx0, ry0, rx1, ry1 = pick(n, (1, 11, 14, 14), (1, 17, 22, 21), (2, 22, 29, 28))
    c.part(rect(rx0, ry0, rx1, ry1), BEIGE)
    tick = pick(n, 2, 2, 3)
    for x in pick(n, (3, 7, 11), (5, 11, 17), (6, 15, 24)):
        width = pick(n, 1, 2, 2)
        c.put(rect(x, ry0 + 1, x + width - 1, ry0 + tick), BEIGE.line)
        marker(c, x, 1, ry0 - 2)


def earlier_pixels(n):
    """A blue arrow that points left, beside a slice marker (drawn by `earlier`)."""
    tip, y0, y1, depth, end = pick(n, (1, 8, 9, 4, 9), (1, 12, 14, 6, 14), (2, 15, 18, 7, 19))
    return arrow_left(tip, y0, y1, depth, end)


def earlier(c):
    n = c.n
    marker(c, pick(n, 12, 18, 24), 1, n - 2)
    c.part(earlier_pixels(n), BLUE)


def later(c):
    n = c.n
    x = pick(n, 12, 18, 24)
    width = pick(n, 1, 2, 2)
    marker(c, n - x - width, 1, n - 2)
    c.part(mirror_x(earlier_pixels(n), n), BLUE)


# ---- Marker links ----
def links(n):
    """The segments and the radii of two chain links that hold each other, from the bottom left
    to the top right."""
    s = n / 16
    outer, inner = pick(n, (2.9, 1.4), (4.2, 2.1), (5.6, 2.8))
    return (3.8 * s, 12.2 * s, 7.4 * s, 8.6 * s), (8.6 * s, 7.4 * s, 12.2 * s, 3.8 * s), outer, inner


def link(c):
    n = c.n
    first, second, outer, inner = links(n)
    a = chain_link(*first, outer, inner)
    c.part(a, STEEL)
    c.part(chain_link(*second, outer, inner), STEEL)
    # The first link passes in front of the second at its lower crossing.
    front = {(x, y) for x, y in a if x + y >= n - pick(n, 1, 1, 2) and (x, y) in
             capsule(*second, outer + 1)}
    c.part(front, STEEL, outline=0)


def unlink(c):
    """The chain links, open where they held each other, and short lines where they broke."""
    n = c.n
    first, second, outer, inner = links(n)
    # x - y grows along the chain, up to the right, and it is 0 at the middle of the icon.
    gap = pick(n, 2.5, 2.5, 3.0)
    c.part({(x, y) for x, y in chain_link(*first, outer, inner) if x - y < -gap}, STEEL)
    c.part({(x, y) for x, y in chain_link(*second, outer, inner) if x - y > gap}, STEEL)
    if n > 16:
        # At 16 pixels, the lines would close the gap.
        for part in pick(n, None, (line(7, 7, 9, 9), line(14, 14, 16, 16)),
                         (line(9, 9, 12, 12), line(19, 19, 22, 22))):
            c.put(part, PLASTIC.line)


def circle(cx, cy, r, half):
    """The pixels whose centers are at most `half` from the circle of radius r: a ring without
    holes on the diagonals."""
    return {(x, y) for x in range(math.floor(cx - r) - 2, math.ceil(cx + r) + 2)
            for y in range(math.floor(cy - r) - 2, math.ceil(cy + r) + 2)
            if abs(math.hypot(x + 0.5 - cx, y + 0.5 - cy) - r) <= half}


def relink(c):
    """A green arrow around the chain links: link again."""
    n = c.n
    s = n / 16
    cx = cy = n / 2
    # A ring around three quarters, open at the top right, with its head at the top.
    r, half, width, depth = pick(n, (6.5, 0.55, 1, 3), (9.6, 1.0, 2, 5), (12.6, 1.1, 2, 6))
    ring = {(x, y) for x, y in circle(cx, cy, r, half) if not (x + 0.5 > cx and y + 0.5 < cy)}
    top = min(y for _, y in ring)
    head = {(round(cx) + i, y) for i in range(depth)
            for y in range(top - (depth - 1 - i), top + width + (depth - 1 - i))}
    if n > 16:
        c.part(ring | head, GREEN)
    else:
        # An outline would fill the ring of one pixel.
        c.put(ring | head, GREEN.dark)
    outer, inner = pick(n, (2.3, 1.0), (3.0, 1.4), (3.9, 1.9))
    if n == 16:
        # One link: two would not fit in the ring.
        c.part(chain_link(6.0, 10.0, 10.0, 6.0, outer, inner), STEEL)
    else:
        c.part(chain_link(5.0 * s, 11.0 * s, 7.6 * s, 8.4 * s, outer, inner), STEEL)
        c.part(chain_link(8.4 * s, 7.6 * s, 11.0 * s, 5.0 * s, outer, inner), STEEL)


def shared(c):
    """Two track lanes, and one slice marker across both."""
    n = c.n
    for lane in pick(n, ((1, 4, 14, 7), (1, 10, 14, 13)),
                     ((1, 6, 22, 11), (1, 15, 22, 20)),
                     ((1, 8, 30, 15), (1, 20, 30, 27))):
        c.part(rect(*lane), SCREEN, light=False, dark=False)
        x0, y0, x1, y1 = lane
        mid = (y0 + y1) // 2
        c.put(rect(x0 + 1, mid, x1 - 1, mid + pick(n, 0, 1, 1)), TEAL)
    marker(c, pick(n, 7, 11, 15), 0, n - 1)


# ---- View and output ----
def magnet(c):
    """A red horseshoe magnet with steel poles at the top."""
    n = c.n
    x0, x1, top, arm, cy, outer = pick(n, (2, 13, 1, 4, 8.5, 6.0), (3, 20, 1, 5, 12.5, 9.0),
                                       (4, 27, 2, 7, 16.5, 12.0))
    cx = (x0 + x1 + 1) / 2
    bend = {(x, y) for x, y in disc(cx, cy, outer) - disc(cx, cy, outer - arm) if y + 0.5 >= cy}
    arms = rect(x0, top, x0 + arm - 1, math.floor(cy)) | rect(x1 - arm + 1, top, x1, math.floor(cy))
    c.part(bend | arms, RED)
    pole = pick(n, 3, 4, 5)
    for x in (x0, x1 - arm + 1):
        c.part(rect(x, top, x + arm - 1, top + pole - 1), STEEL)


def follow(c):
    """The corners of a viewfinder around a red playhead."""
    n = c.n
    edge, length, width = pick(n, (1, 4, 1), (1, 6, 2), (2, 8, 2))
    far = n - 1 - edge
    corners = set()
    for x, dx in ((edge, 1), (far, -1)):
        for y, dy in ((edge, 1), (far, -1)):
            for i in range(width):
                corners |= {(x + dx * k, y + dy * i) for k in range(length)}
                corners |= {(x + dx * i, y + dy * k) for k in range(length)}
    c.part(corners, BLUE, outline=0, light=False, dark=width > 1)
    x = pick(n, 7, 11, 15)
    playhead(c, x, pick(n, 3, 4, 6), n - 1 - pick(n, 3, 4, 6))


# The letter F of the hexadecimal display, in a pixel font: one drawing for each icon size.
LETTER_F = {
    16: ("XXX", "X..", "XX.", "X..", "X.."),
    24: ("XXXX", "X...", "X...", "XXX.", "X...", "X...", "X..."),
    32: ("XXXXX", "XXXXX", "XX...", "XX...", "XXXX.", "XXXX.", "XX...", "XX...", "XX...", "XX..."),
}


def hex_display(c):
    """A small screen that shows FF in amber: the highest #WAV number of the FF limit."""
    n = c.n
    x0, y0, x1, y1 = pick(n, (1, 3, 14, 12), (1, 5, 22, 18), (2, 6, 29, 25))
    c.part(rect(x0, y0, x1, y1), SCREEN, light=False, dark=False)
    rows = LETTER_F[n]
    width, height = len(rows[0]), len(rows)
    gap = pick(n, 2, 2, 3)
    left = x0 + (x1 - x0 + 1 - (2 * width + gap)) // 2
    top = y0 + (y1 - y0 + 1 - height) // 2
    for start in (left, left + width + gap):
        c.put({(start + x, top + y) for y, row in enumerate(rows) for x, char in enumerate(row)
               if char == "X"}, AMBER.base)


ICONS = {
    "undo": undo,
    "redo": redo,
    "scissors": scissors,
    "copy": copy,
    "clipboard": clipboard,
    "marquee": marquee,
    "deselect": deselect,
    "marker": add_marker,
    "remove": remove_marker,
    "quantize": quantize,
    "earlier": earlier,
    "later": later,
    "link": link,
    "unlink": unlink,
    "relink": relink,
    "shared": shared,
    "magnet": magnet,
    "follow": follow,
    "hex": hex_display,
}


def draw(name, n):
    c = Canvas(n)
    ICONS[name](c)
    return c.image()
