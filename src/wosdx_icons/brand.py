# The one source of the brand mark: colors, waveform geometry and the pixel layouts of the
# small icons. The geometry comes from src-tauri/icons/app.svg in the core repository
# (a 128-unit square, y points down).
NAVY = (0x18, 0x21, 0x2E)
TEAL = (0x57, 0xD5, 0xC3)
AMBER = (0xF5, 0xBB, 0x54)
FACE = (0xD4, 0xD0, 0xC8)  # The face color of the classic theme (--wos-chrome in core).

BARS = ((32, 48, 80), (48, 32, 96), (64, 24, 104), (80, 40, 88), (96, 56, 72))  # (x, y0, y1)
TICKS = ((20, 32), (96, 108))  # Short zero-line ticks at y = 64: (x0, x1).
MARKER = (72, 16, 112)  # The amber slice marker: (x, y0, y1).
STROKE = 8  # Width of the bars and ticks, with round caps.
MARKER_W = 4  # Width of the marker, with flat caps.

# Screen layouts of the pixel icons, in pixels. The five bars are BARS from left to right; the
# marker is between the third and the fourth bar.
#   bar: bar width; gap: space between bars; mgap: space on each side of the marker;
#   tick: length of the zero-line ticks outside the first and last bar; pad: empty columns at
#   the left and right screen edges; rows: screen height; heights: the five bar heights;
#   marker: the marker height; zero: draw the faint zero line across the screen.
# Heights are odd so that each column is symmetric about the middle row.
PIXEL = {
    16: dict(bar=1, gap=1, mgap=1, tick=0, pad=0, rows=9, heights=(3, 5, 7, 5, 1), marker=9, zero=False),
    24: dict(bar=1, gap=2, mgap=1, tick=0, pad=1, rows=13, heights=(5, 9, 11, 7, 3), marker=13, zero=False),
    32: dict(bar=2, gap=2, mgap=1, tick=0, pad=1, rows=17, heights=(7, 13, 15, 9, 5), marker=17, zero=False),
    48: dict(bar=2, gap=2, mgap=1, tick=3, pad=4, rows=25, heights=(7, 15, 17, 11, 5), marker=19, zero=True),
    64: dict(bar=2, gap=2, mgap=1, tick=3, pad=10, rows=33, heights=(11, 19, 23, 15, 7), marker=25, zero=True),
}


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


ZERO_LINE = mix(NAVY, TEAL, 0.27)  # The faint zero line, as on the large screen.

# The empty device: the pixel icon with a screen that shows only a flat line, no audio. Core
# shows it as a 32 CSS pixel picture where no audio is loaded; these are its 1x, 1.5x and 2x
# frames.
EMPTY_SIZES = (32, 48, 64)
EMPTY_LINE = mix(NAVY, TEAL, 0.6)


def pixel_columns(spec):
    """Return the screen columns as (first column, width, height, color), and the screen width."""
    columns, x = [], spec["pad"]
    for _ in range(spec["tick"]):
        columns.append((x, 1, 1, TEAL))
        x += 1
    for i, height in enumerate(spec["heights"]):
        columns.append((x, spec["bar"], height, TEAL))
        x += spec["bar"]
        if i == 2:
            x += spec["mgap"]
            columns.append((x, 1, spec["marker"], AMBER))
            x += 1 + spec["mgap"]
        elif i < 4:
            x += spec["gap"]
    for _ in range(spec["tick"]):
        columns.append((x, 1, 1, TEAL))
        x += 1
    return columns, x + spec["pad"]
