# The retro mouse icons and the key cap, in the style of the controller icons of ui_controls.py:
#
# - The mouse icons: the beige mouse of a classic PC, as in the keyboard picture of
#   ui_pictures.py, with the mark of the gesture beside it. The pressed button or the wheel is lit
#   amber. The marks are amber with an outline, so that they show on each surface: a two-way arrow
#   for a drag, the number of clicks for a double or a triple click, and an up and down arrow for
#   the wheel. Each icon is 32 x 24 CSS pixels: frames of 32 x 24, 48 x 36 and 64 x 48 pixels. The
#   names are <button>-<action> or wheel, for the mouse gestures of the input hints in
#   src/app/hint-areas.ts of the core repository.
# - The key cap: the frame of a beige key, for a CSS border image. Its borders are 2 CSS pixels at
#   the top, the left and the right, and 4 CSS pixels at the bottom, where the front side of the
#   key shows. One pixel in the middle is the top face that the key fills.
from .pixelart import Canvas, Tone, rect
from .ui_controls import glyph, glyph_size
from .ui_icons import AMBER, BEIGE
from .ui_pictures import BEIGE_SIDE, mouse
from .ui_yuancon import DIGITS

SIZES = (24, 36, 48)
# The mouse in each frame, by its height, as in mouse() of ui_pictures.py. The marks: the column
# of their middle, and the half width, the stroke and the length of an arrow.
MOUSE = {
    24: dict(x0=1, x1=13, y0=2, y1=19, top=5, bottom=4, split=10, side=2, wheel=(1, 4, 7),
             mark=23, arrow=(2, 1, 11)),
    36: dict(x0=2, x1=20, y0=3, y1=29, top=7.5, bottom=6, split=15, side=3, wheel=(1, 6, 11),
             mark=35, arrow=(3, 2, 17)),
    48: dict(x0=2, x1=26, y0=4, y1=39, top=10, bottom=8, split=20, side=4, wheel=(2, 8, 16),
             mark=46, arrow=(4, 2, 23)),
}


def two_way(length, half, stroke):
    """A two-way arrow along x, from column 0 to length - 1, with its stroke on rows 0 to
    stroke - 1. Each head has half + 1 columns."""
    out = {(x, y) for x in range(half + 1, length - half - 1) for y in range(stroke)}
    for i in range(half + 1):
        rows = range(-i, stroke + i)
        out |= {(i, y) for y in rows} | {(length - 1 - i, y) for y in rows}
    return out


def gesture(button, action=None):
    def draw(c):
        n = c.height
        m = MOUSE[n]
        mouse(c, m, button)
        # The mark: beside the mouse, about the middle of its top face.
        middle = (m["y0"] + m["y1"] + 1) // 2
        head, stroke, length = m["arrow"]
        if action == "drag" or button == "wheel":
            arrow = two_way(length, head, stroke)
            x = m["mark"] - length // 2
            y = middle - stroke // 2
            if button == "wheel":
                arrow = {(y, x) for x, y in arrow}
                x, y = m["mark"] - stroke // 2, middle - length // 2
            c.part({(x + dx, y + dy) for dx, dy in arrow}, AMBER, light=False, dark=False)
        elif action in ("double", "triple"):
            digit = DIGITS["2" if action == "double" else "3"]
            w, h = glyph_size(digit, n)
            c.part(glyph(digit, n, m["mark"] - (w - 1) // 2, middle - h // 2), AMBER,
                   light=False, dark=False)
    return draw


MICE = {
    **{f"{button}-{action}": gesture(button, action)
       for button in ("left", "right", "middle") for action in ("click", "double", "triple", "drag")},
    "wheel": gesture("wheel"),
}


def draw(name, n):
    c = Canvas(n * 4 // 3, n)
    MICE[name](c)
    return c.image()


# ---- The key cap. ----
def keycap(scale):
    """The frame of the key cap at a display scale: the borders at that scale around one pixel of
    the top face. The outline has no corner pixels."""
    t, b, side = round(2 * scale), round(4 * scale), round(2 * scale)
    w, h = 2 * t + 1, t + 1 + b
    c = Canvas(w, h)
    face = rect(1, 1, w - 2, h - 2 - side)
    front = rect(1, h - 1 - side, w - 2, h - 2)
    c.part(face | front, Tone(BEIGE.base, line=BEIGE.line), light=False, dark=False)
    c.put(front, BEIGE_SIDE.base)
    c.put(rect(1, 1, w - 2, 1) | rect(1, 1, 1, h - 2 - side), BEIGE.light)
    return c.image()
