"""What is written on every freight wagon, drawn with a View of sheet.py in metres. Numbers and keepers are invented.

The signs follow photos and the usual rules (UIC 438-2 for the number, EN 15877-1 for the signs). They are simplified, and the maker's plate
and the real owners are left out on purpose.
"""
import math

WHITE, BLACK, YELLOW, ORANGE, RED, BLUE = (0.93, 0.93, 0.92), (0.05, 0.05, 0.05), (0.96, 0.78, 0.05), (1.0, 0.55, 0.0), (0.82, 0.08, 0.07), (0.05, 0.25, 0.60)


def check_digit(number):
    """The last figure of the number of a wagon, by the rule of the UIC: every other figure counts twice."""
    s = 0
    for i, c in enumerate(reversed([c for c in number if c.isdigit()])):
        n = int(c) * (2 if i % 2 == 0 else 1)
        s += n // 10 + n % 10
    return str(-s % 10)


def decimal(x, digits=1):
    return f"{x:.{digits}f}".replace(".", ",")


def number(v, u, z, keeper, eleven, kind, colour=WHITE, size=0.09):
    """
    The block with number, keeper and type: "37 80 7840 123" gets its check digit. (u, z) is the upper left corner; it is about
    size * 9.6 wide and size * 4.2 high.
    """
    a, b, c, d = eleven.split()
    t = lambda s, x, line, k=1.0, **more: v.text(s, u + x * size, z - line * size, size * 1.25 * k, colour, 0.0, bold=0.005, **more)
    t(f"{a}  RIV" if a[0] in "03" else a, 0, 1.0)
    t(f"{b}  D-{keeper}", 0, 2.25)
    t(f"{c} {d}-{check_digit(eleven)}", 0, 3.5)
    t(kind, 6.9, 3.5, 0.9)


def frame(v, u, z, w, h, colour=WHITE, line=0.008):
    """A frame from its upper left corner."""
    v.stroke([(u, z), (u + w, z), (u + w, z - h), (u, z - h)], line, colour, closed=True)


def load_table(v, u, z, rows, colour=WHITE, size=0.062):
    """
    What may be loaded: rows like ("S", (40.0, 48.0, 58.0, 66.0)) in tonnes for the classes of lines A to D. An empty 00,0 and 120 km/h
    belong to the stars, ("120", (0.0,)). From its upper left corner, 9 x (rows + 1) * 1.45 times the size.
    """
    w, h = size * 11.2, size * 1.45
    n = len(rows) + 1
    frame(v, u, z, w, h * n, colour, size * 0.10)
    for i in range(1, n):
        v.stroke([(u, z - h * i), (u + w, z - h * i)], size * 0.07, colour)
    for k in range(4):
        x = u + size * (2.2 + 2.25 * k)
        # No lines through a row with a single value
        v.stroke([(x, z), (x, z - h * (n if k == 0 else 1 + sum(len(tons) > 1 for _, tons in rows)))], size * 0.07, colour)
        v.text("ABCD"[k], x + size * 1.1, z - h * 0.76, size * 1.2, colour, bold=0.006)
    for i, (name, tons) in enumerate(rows, 1):
        v.text(name, u + size * 1.1, z - h * (i + 0.76), size * (1.2 if len(name) < 3 else 0.85), colour, bold=0.006)
        for k, t in enumerate(tons):
            x = u + size * (2.2 + 2.25 * (k + 0.5 if len(tons) > 1 else 2))
            v.text(f"{t:04.1f}".replace(".", ","), x, z - h * (i + 0.76), size * 1.05, colour)


def tare(v, u, z, kilos, hand_brake=None, colour=WHITE, size=0.075):
    """The mass of the empty wagon, and below a line the braked weight of the parking brake in tonnes, in a frame around it."""
    v.text(f"{kilos // 1000} {kilos % 1000:03d} kg", u + size * 3, z - size * 1.1, size * 1.2, colour, bold=0.006)
    if hand_brake:
        v.stroke([(u, z - size * 1.5), (u + size * 6, z - size * 1.5)], size * 0.08, colour)
        v.text(f"{hand_brake} t", u + size * 3, z - size * 2.6, size * 1.2, colour, bold=0.006)
        frame(v, u, z, size * 6, size * 3.0, colour, size * 0.09)


def span(v, u, z, metres, colour=WHITE, size=0.06, digits=2, inwards=False):
    """A length between two bars, as for the length over buffers; `inwards` for the distance of the pivots, with arrows."""
    s = f"{decimal(metres, digits)} m"
    v.text(s, u, z, size * 1.2, colour, bold=0.006)
    for a in (-1, 1):
        x = u + a * size * (len(s) * 0.36 + 0.5)
        v.stroke([(x, z + size * 0.42), (x + a * size * 1.0, z + size * 0.42)], size * 0.12, colour)
        if inwards:
            v.fill([(x - a * size * 0.3, z + size * 0.42), (x + a * size * 0.25, z + size * 0.75), (x + a * size * 0.25, z + size * 0.09)], colour)
        else:
            v.stroke([(x + a * size, z), (x + a * size, z + size * 0.85)], size * 0.14, colour)


def brake(v, u, z, text="KE-GP-A (K)", colour=WHITE, size=0.06):
    """Type of the brake; the (K) in a circle would be for composite blocks."""
    v.text(text, u, z, size * 1.25, colour, 0.0, bold=0.006)


def revision(v, u, z, colour=WHITE, size=0.05, text="6 REV   WBW   14.03.24"):
    """Period in years, workshop and day of the last revision, in a frame with a line below for extensions. Upper left corner."""
    w = size * 14
    frame(v, u, z, w, size * 3.0, colour, size * 0.09)
    v.stroke([(u, z - size * 1.6), (u + w, z - size * 1.6)], size * 0.07, colour)
    v.text(text, u + w / 2, z - size * 1.2, size * 1.1, colour)
    v.text("+ 3 M", u + size * 1.8, z - size * 2.65, size * 0.9, colour)


def lifting(v, u, z, colour=WHITE, size=0.10):
    """Where the wagon may be lifted or jacked up: two hooks above a beam."""
    v.stroke([(u - size, z), (u + size, z)], size * 0.16, colour)
    for a in (-1, 1):
        v.stroke([(u + a * size * 0.8, z), (u + a * size * 0.8, z + size * 0.5), (u, z + size * 1.1)], size * 0.10, colour)


def wire_warning(v, u, z, size=0.16):
    """The warning of the overhead line: a yellow triangle with a flash, next to every ladder."""
    h = size * 0.87
    v.fill([(u - size / 2, z), (u + size / 2, z), (u, z + h)], BLACK)
    v.fill([(u - size * 0.40, z + size * 0.055), (u + size * 0.40, z + size * 0.055), (u, z + h - size * 0.11)], YELLOW)
    f = lambda a, b: (u + a * size, z + b * size)
    v.fill([f(0.05, 0.58), f(-0.10, 0.33), f(-0.01, 0.35)], BLACK)
    v.fill([f(-0.03, 0.37), f(0.10, 0.37), f(-0.06, 0.12)], BLACK)


def hazard(v, u, z, danger, substance, w=0.40, h=0.30):
    """The orange plate for dangerous goods, 40 x 30 cm: number of the danger above, UN number below. (u, z) is its middle."""
    v.box(u, z, w, h, BLACK)
    for a in (-1, 1):
        v.box(u, z + a * h * 0.245, w * 0.945, h * 0.43, ORANGE)
    for s, a in ((danger, 1), (substance, -1)):
        v.text(s, u, z + a * h * 0.245 - h * 0.155, h * 0.43, BLACK, bold=0.02)


def danger_label(v, u, z, kind="3", size=0.25):
    """A label for dangerous goods, standing on its corner: "3" for flammable liquids (red) or "env" for dangers to the environment (white)."""
    d = size * 0.7071
    square = lambda k: [(u - d * k, z), (u, z - d * k), (u + d * k, z), (u, z + d * k)]
    if kind == "env":
        v.fill(square(1), BLACK)
        v.fill(square(0.93), WHITE)
        # A dead fish and a tree, much simplified
        v.fill([(u - 0.30 * d, z - 0.16 * d), (u + 0.05 * d, z - 0.05 * d), (u + 0.38 * d, z - 0.16 * d), (u + 0.05 * d, z - 0.27 * d)], BLACK)
        v.stroke([(u - 0.05 * d, z - 0.02 * d), (u - 0.05 * d, z + 0.45 * d), (u + 0.12 * d, z + 0.55 * d)], 0.06 * d, BLACK)
        v.stroke([(u - 0.05 * d, z + 0.18 * d), (u - 0.25 * d, z + 0.36 * d)], 0.05 * d, BLACK)
        return
    v.fill(square(1), RED)
    v.stroke([tuple(p) for p in square(0.90)], size * 0.012, BLACK, closed=True)
    flame = [(-0.22, 0.12), (-0.26, 0.28), (-0.12, 0.42), (-0.10, 0.62), (0.06, 0.48), (0.08, 0.34), (0.16, 0.42), (0.24, 0.26), (0.18, 0.12)]
    mid = (u, z + 0.25 * d)
    for a, b in zip(flame, flame[1:] + flame[:1]):
        v.fill([mid, (u + a[0] * d, z + a[1] * d), (u + b[0] * d, z + b[1] * d)], BLACK)
    v.box(u, z + 0.05 * d, 0.56 * d, 0.05 * d, BLACK)
    v.text(kind, u, z - 0.72 * d, 0.42 * d, BLACK, bold=0.02)


def stripes(v, u0, z0, u1, z1, pitch=0.16):
    """Yellow and black at edges that somebody may run into, or where the wagon may be pushed."""
    v.box((u0 + u1) / 2, (z0 + z1) / 2, u1 - u0, z1 - z0, YELLOW)
    h, x = z1 - z0, u0
    while x < u1:
        p = [(x, z0), (x + pitch / 2, z0), (x + pitch / 2 + h, z1), (x + h, z1)]
        v.fill([(min(max(a, u0), u1), b) for a, b in p], BLACK)
        x += pitch


def wb(v, u, z, s, colour):
    """The sign of the invented railway WB as on its other vehicles: the letters between two slanting bars. s is the height of the letters / 0.73."""
    import numpy as np
    import sheet
    tris, _ = sheet._triangles("WB", 0.045)
    points = np.array(tris).reshape(-1, 2)
    low, h = points[:, 1].min() * s, np.ptp(points[:, 1]) * s
    v.text("WB", u, z - low, s, colour, bold=0.045)
    for a in (-1, 1):
        c = u + a * s * 0.98
        v.fill([(c - 0.20 * s, z), (c + 0.02 * s, z), (c + 0.20 * s, z + h), (c - 0.02 * s, z + h)], colour)
