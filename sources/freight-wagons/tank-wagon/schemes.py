"""The liveries of the tank wagon. All companies and their marks are invented."""
import math
import numpy as np
import writing
from writing import BLACK, WHITE

SIDES = ("left", "right")
MID = 2.65  # the height of the middle of the tank, where its skin stands upright


def start(tank, frame, board):
    import wagon
    from liveries import Paint
    p = Paint(wagon.LAYOUT, tank)
    everywhere = lambda u, v: np.ones_like(u)
    for side in SIDES:
        p.fill("frame_" + side, everywhere, frame)
        p.fill("board_" + side, everywhere, board)
    return p


def lettering(p, keeper, eleven, danger, substance, ink, band, place):
    """What every wagon of this kind has on its boards, its tank and its saddles."""
    from liveries import inside
    import wagon
    for side in SIDES:
        b = p.view("board_" + side)
        writing.number(b, -6.78, 1.95, keeper, eleven, "Zacns")
        writing.tare(b, -6.78, 1.44, 24200, 20, size=0.066)
        b.text("95 000 l", -6.78, 1.10, 0.075, WHITE, 0.0, bold=0.005)
        writing.revision(b, -6.35, 1.36, size=0.042, text="6 REV   WBW   14.03.24")
        writing.span(b, -6.06, 1.10, 16.88, size=0.05)
        writing.danger_label(b, -5.55, 1.72, "3", 0.27)
        writing.danger_label(b, -5.55, 1.32, "env", 0.25)
        writing.load_table(b, -5.32, 1.94, (("S", (39.8, 47.8, 55.8, 65.8)), ("120", (0.0,))), size=0.060)
        writing.hazard(b, -4.78, 1.20, danger, substance)
        b.text("Heimatbf " + place, -5.32, 1.60, 0.055, WHITE, 0.0)
        b.text("Benzin" if substance == "1203" else "Dieselkraftstoff", -5.32, 1.50, 0.055, WHITE, 0.0)
        # The band and the signs in the middle; the right side is seen the other way round
        s = 1 if side == "left" else -1
        mid = s * wagon.BAND
        p.fill(side, inside(mid - 0.135, MID - 1.9, mid + 0.135, MID + 1.95), band)
        t = p.view(side)
        t.stroke([(mid - 0.14, MID - 0.72), (mid, MID - 0.80), (mid + 0.14, MID - 0.72)], 0.03, BLACK)
        writing.wire_warning(t, mid - 0.34, MID + 0.10, 0.19)
        t.text("L4BH", 5.10, MID - 0.66, 0.11, ink, 0.0, bold=0.005)
        t.text("05.28 L", 5.50, MID - 0.66, 0.09, ink, 0.0, bold=0.005)
        t.text("Höchstzulässiger Betriebsdruck 3 bar", 4.95, MID - 0.80, 0.055, ink, 0.0)
        f = p.view("frame_" + side)
        for y in (-5.52, 5.52):
            writing.lifting(f, y + 0.72, 1.00, size=0.07)
        writing.span(f, 6.9, 1.01, 11.04, size=0.05, inwards=True)
        writing.stripes(f, 5.26, 0.94, 5.80, 1.14, 0.12)
    e = p.view("front")  # beside the ladder
    writing.wire_warning(e, 0.62, MID + 0.45, 0.20)
    writing.wire_warning(e, -0.62, MID + 0.45, 0.20)


def thick(t, text, u, z, size, colour, align):
    """Bold large letters. Not with `bold` of View.text, which tears the bar out of a large A."""
    for a in np.arange(8) * math.pi / 4:
        t.text(text, u + 0.022 * size * math.cos(a), z + 0.022 * size * math.sin(a), size, colour, align)


def split(t, a, b, z, size, colour, gap=0.12):
    """Large letters, with the rib at 2.87 m between two parts of a word, as on the real wagons."""
    thick(t, a, 2.87 - gap, z, size, colour, 1.0)
    thick(t, b, 2.87 + gap, z, size, colour, 0.0)


# ---- Marks

def fan(v, middle, points, colour):
    """A shape round its middle, drawn at once so that no seams show."""
    v._fill([v.pixels([middle, a, b]) for a, b in zip(points, points[1:] + points[:1])], colour)


def drop(v, u, z, s, colour, light):
    """Tankoro: a drop that leans forward, with a stroke of light."""
    c, tip = (u, z + 0.42 * s), (0.50, 0.80)
    # Round from where one straight line from the tip touches the circle to where the other one does
    middle, half = math.atan2(tip[1], tip[0]), math.acos(0.44 / math.hypot(*tip))
    a = np.linspace(middle + half, middle - half + 2 * math.pi, 28)
    fan(v, c, [(c[0] + tip[0] * s, c[1] + tip[1] * s)] + [(c[0] + 0.44 * s * math.cos(t), c[1] + 0.44 * s * math.sin(t)) for t in a], colour)
    t = np.linspace(math.radians(165), math.radians(235), 8)
    v.stroke([(c[0] + 0.30 * s * math.cos(k), c[1] + 0.30 * s * math.sin(k)) for k in t], 0.08 * s, light)


def chevrons(v, u, z, s, colours):
    """Railvanta: three arrows one after the other."""
    for i, c in enumerate(colours):
        x = u + i * 0.42 * s
        v.fill([(x, z), (x + 0.26 * s, z), (x + 0.62 * s, z + 0.5 * s), (x + 0.36 * s, z + 0.5 * s)], c)
        v.fill([(x + 0.36 * s, z + 0.5 * s), (x + 0.62 * s, z + 0.5 * s), (x + 0.26 * s, z + s), (x, z + s)], c)


def gable(v, u, z, s, colour, door):
    """Wagenkontor Nord: a warehouse of the coast, with steps at its gable, a gate and a hatch, above a rail."""
    low = z + 0.16 * s
    for i, w in enumerate((0.84, 0.64, 0.44, 0.24)):
        top = low + (0.52 + 0.14 * i) * s
        v.fill([(u - w * s / 2, low), (u + w * s / 2, low), (u + w * s / 2, top), (u - w * s / 2, top)], colour)
    v.box(u, low + 0.17 * s, 0.26 * s, 0.34 * s, door)
    v.box(u, low + 0.60 * s, 0.13 * s, 0.14 * s, door)
    v.box(u, z + 0.04 * s, 1.1 * s, 0.07 * s, colour)


# ---- Liveries

def wb_cargo():
    red = "#c4161c"
    p = start("#b4b8ba", "#33373b", "#2b2f33")
    lettering(p, "WBC", "37 80 7840 312", "33", "1203", BLACK, (0.93, 0.93, 0.92), "Neuss Gbf")
    for side in SIDES:
        t = p.view(side)
        writing.wb(t, -3.83, MID + 0.02, 0.80, (0.77, 0.086, 0.11))
        split(t, "WB", "Cargo", MID + 0.06, 0.72, (0.77, 0.086, 0.11))
    for end in ("front", "rear"):
        p.fill(end, lambda u, v: np.hypot(u, v - MID) - 1.52, red)
    return p


def tankoro():
    teal = (0.05, 0.66, 0.66)
    p = start("#1d4484", "#1b2a45", "#1b2a45")
    for side, k in (("left", 1), ("right", -1)):  # a band that leans, and a thin one behind it: the same rings on both sides, so that they meet on top
        p.fill(side, lambda u, v, k=k: 0.62 - np.abs(k * u + 4.55 - 0.45 * (v - MID)), "#0da8a8")
        p.fill(side, lambda u, v, k=k: 0.07 - np.abs(k * u + 3.72 - 0.45 * (v - MID)), "#e9ecec")
    lettering(p, "TKO", "37 80 7838 046", "33", "1203", WHITE, WHITE, "Gelsenkirchen")
    for side, u in (("left", 2.28), ("right", -5.38)):
        t = p.view(side)
        drop(t, u, MID - 0.02, 0.78, teal, WHITE)
        thick(t, "TANKORO", u + 0.69, MID + 0.17, 0.51, WHITE, 0.0)
    return p


def railvanta():
    orange, grey = (0.93, 0.42, 0.05), (0.27, 0.29, 0.31)
    p = start("#dfe1df", "#3c4043", "#33373a")
    for end in ("front", "rear"):
        p.fill(end, lambda u, v: np.ones_like(u), orange)
    for side in SIDES:  # orange from the ends, cut like the arrows
        p.fill(side, lambda u, v: np.abs(u) - 5.55 - 0.42 * np.abs(v - MID), orange)
    lettering(p, "RVT", "37 80 7841 205", "33", "1203", grey, orange, "Ingolstadt Nord")
    for side in SIDES:
        t = p.view(side)
        chevrons(t, -4.45, MID - 0.05, 0.85, (orange, orange, grey))
        split(t, "RAIL", "VANTA", MID + 0.10, 0.66, grey, 0.07)
    return p


def wagenkontor():
    sand = (0.90, 0.84, 0.66)
    p = start("#3e4447", "#2a2d2f", "#2a2d2f")
    lettering(p, "WKN", "37 80 7839 128", "30", "1202", WHITE, sand, "Hamburg Hohe Schaar")
    for side in SIDES:
        t = p.view(side)
        gable(t, -3.83, MID - 0.12, 1.15, sand, (0.243, 0.267, 0.278))
        split(t, "Wagen", "kontor", MID + 0.40, 0.56, sand, 0.07)
        split(t, "", "Nord", MID - 0.14, 0.56, sand)
    return p


LIVERIES = {"wb-cargo": wb_cargo, "tankoro": tankoro, "railvanta": railvanta, "wagenkontor-nord": wagenkontor}
