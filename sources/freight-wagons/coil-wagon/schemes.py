"""The liveries of the coil wagon. All companies and their marks are invented; the marks are those of the tank wagon."""
import importlib.util
import os
import numpy as np
import writing
from writing import BLACK, RED, WHITE

_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tank-wagon", "schemes.py")
_spec = importlib.util.spec_from_file_location("marks", _path)
marks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(marks)
thick = marks.thick

SIDES = ("left", "right")


def start(cloth, steel, board):
    """Cover, end walls and frame, and the sheets with the writing."""
    import wagon
    from liveries import Paint
    p = Paint(wagon.LAYOUT, steel)
    everywhere = lambda u, v: np.ones_like(u)
    for side in SIDES:
        p.fill(side, everywhere, cloth)
        p.fill("number_" + side, everywhere, board)
        p.fill("signs_" + side, everywhere, board)
    return p


def no_hump(v, u, z, r, ink):
    """Not to be pushed over a hump: a wagon on a hill in a red ring, crossed out."""
    v.disc(u, z, r, WHITE)
    t = np.linspace(-0.72, 0.72, 15)
    v.stroke([(u + a * r, z - (0.22 + 0.45 * a * a) * r) for a in t], 0.07 * r, BLACK)
    v.box(u, z + 0.12 * r, 0.80 * r, 0.24 * r, BLACK)
    for a in (-1, 1):
        v.disc(u + a * 0.25 * r, z - 0.08 * r, 0.10 * r, BLACK)
    v.ring(u, z, r * 0.91, r * 0.17, RED)
    v.stroke([(u - 0.62 * r, z + 0.62 * r), (u + 0.62 * r, z - 0.62 * r)], 0.13 * r, RED)


def lettering(p, keeper, eleven, board_ink, steel_ink, home):
    """What every wagon of this kind has on the sheets at the ends of its cover, on the frame and on the end walls."""
    a, b, c, d = eleven.split()
    for side in SIDES:
        n = p.view("number_" + side)
        u = -5.28
        n.text(home, u + 0.07, 2.35, 0.055, board_ink, 0.0)
        # A holder with wire for the waybill, and the sign of the gauge
        n.box(u + 0.45, 2.19, 0.30, 0.24, (0.55, 0.56, 0.56))
        n.box(u + 0.45, 2.19, 0.26, 0.20, WHITE)
        for k in range(6):
            n.stroke([(u + 0.325 + 0.05 * k, 2.08), (u + 0.325 + 0.05 * k, 2.30)], 0.004, (0.35, 0.36, 0.36))
        n.box(u + 0.72, 2.20, 0.18, 0.16, board_ink, line=0.010)
        n.text("G1", u + 0.72, 2.165, 0.09, board_ink, bold=0.005)
        t = lambda s, x, z, size: n.text(s, u + x, z, size, board_ink, 0.0, bold=0.005)
        t(f"{a}  TEN", 0.07, 1.93, 0.115)
        t("GE", 0.66, 1.93, 0.105)
        n.box(u + 0.74, 1.968, 0.20, 0.125, board_ink, line=0.008)
        t(f"{b}  D-{keeper}", 0.07, 1.785, 0.115)
        t(f"{c}  {d}-{writing.check_digit(eleven)}", 0.07, 1.64, 0.115)
        t("Shimmns", 0.07, 1.505, 0.105)
        # Limits of [1] in wagon.py for A, B2, C3 and D4
        writing.load_table(n, u + 0.07, 1.44, (("S", (37.0, 49.0, 59.0, 67.0)), ("120", (0.0,))), board_ink, 0.060)
        s = p.view("signs_" + side)
        u = 4.42
        no_hump(s, u + 0.33, 2.09, 0.25, board_ink)
        s.text("Nicht abstoßen", u + 0.43, 1.70, 0.070, board_ink, bold=0.005)
        s.text("und ablaufen lassen", u + 0.43, 1.61, 0.070, board_ink, bold=0.005)
        writing.revision(s, u + 0.09, 1.52, board_ink, 0.048)
        s.text("Haube vor dem Verschieben", u + 0.09, 1.29, 0.046, board_ink, 0.0)
        s.text("an beiden Enden entriegeln", u + 0.09, 1.23, 0.046, board_ink, 0.0)
        w = p.view("web_" + side)
        writing.tare(w, -0.44, 0.92, 23000, 20, steel_ink, 0.062)
        writing.brake(w, 0.02, 0.86, "KE-GP-A (K)", steel_ink, 0.055)
        w.text("MAX 58 t", 0.02, 0.77, 0.055, steel_ink, 0.0)
        writing.span(w, -0.14, 0.61, 12.04, steel_ink, 0.055)
        writing.span(w, 0.90, 0.61, 7.00, steel_ink, 0.055, inwards=True)
        w.text("5 Mulden", 0.60, 0.86, 0.060, steel_ink, 0.0, bold=0.005)
        w.text("Coil  Ø 800 - 2700 mm", 0.60, 0.77, 0.055, steel_ink, 0.0)
        f = p.view("frame_" + side)
        for y in (-3.5, 3.5):
            writing.lifting(f, y, 0.93, steel_ink, 0.04)
    for end in ("front", "rear"):
        e = p.view(end)
        for x in (-0.75, 0.75):
            writing.wire_warning(e, x, 2.55, 0.20)
        writing.wire_warning(e, 0.0, 3.55, 0.20)
        e.text(f"{c} {d}-{writing.check_digit(eleven)}", 0.0, 3.32, 0.11, steel_ink, bold=0.005)
        for s in (-1, 1):  # bright edges at the corner posts
            writing.stripes(e, *sorted((s * 1.15, s * 1.39))[:1], 0.82, sorted((s * 1.15, s * 1.39))[1], 0.96, 0.12)


def wb_cargo():
    p = start("#b3161b", "#565b5f", "#565b5f")
    lettering(p, "WBC", "37 80 4668 214", WHITE, WHITE, "Heimatbf Duisburg Süd")
    for side in SIDES:
        t = p.view(side)
        writing.wb(t, -1.15, 2.12, 1.05, WHITE)
        thick(t, "Cargo", 0.15, 2.13, 1.00, WHITE, 0.0)
    return p


def wagenkontor():
    sand, blue = (0.88, 0.82, 0.65), "#21426b"
    p = start(blue, "#c9bb92", "#c9bb92")
    lettering(p, "WKN", "37 80 4672 531", BLACK, BLACK, "Heimatbf Bremen")
    for side in SIDES:
        t = p.view(side)
        marks.gable(t, -2.70, 1.92, 1.35, sand, (0.129, 0.259, 0.420))
        thick(t, "Wagenkontor", -1.70, 2.58, 0.64, sand, 0.0)
        thick(t, "Nord", -1.70, 1.94, 0.64, sand, 0.0)
    return p


def wagenkontor_sand():
    blue = (0.13, 0.25, 0.41)
    p = start("#b9a87c", "#2b4868", "#2b4868")
    lettering(p, "WKN", "37 80 4672 608", WHITE, WHITE, "Heimatbf Bremen")
    for side in SIDES:
        t = p.view(side)
        marks.gable(t, -2.70, 1.92, 1.35, blue, (0.725, 0.66, 0.486))
        thick(t, "Wagenkontor", -1.70, 2.58, 0.64, blue, 0.0)
        thick(t, "Nord", -1.70, 1.94, 0.64, blue, 0.0)
    return p


def railvanta():
    orange, light = (0.93, 0.42, 0.05), (0.90, 0.91, 0.90)
    p = start("#63696c", "#b9bdbd", "#b9bdbd")
    lettering(p, "RVT", "37 80 4677 356", BLACK, BLACK, "Heimatbf Salzgitter")
    for side in SIDES:
        t = p.view(side)
        marks.chevrons(t, -3.45, 2.02, 1.10, (orange, orange, light))
        thick(t, "RAILVANTA", -1.55, 2.20, 0.80, light, 0.0)
    return p


LIVERIES = {"wb-cargo": wb_cargo, "wagenkontor-nord": wagenkontor, "wagenkontor-sand": wagenkontor_sand, "railvanta": railvanta}
