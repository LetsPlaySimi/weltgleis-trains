"""The liveries of the hopper wagon. All companies are invented; their marks are those on the tank wagon."""
import importlib.util
import os
import numpy as np
import inner
import wagon
import writing
from writing import BLACK, WHITE

_spec = importlib.util.spec_from_file_location("tank_schemes", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tank-wagon", "schemes.py"))
marks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(marks)
thick = marks.thick
SIDES = ("left", "right")
up = wagon.side_way  # height above the rails -> place on the texture, above the flap


def capacity(v, u, z, text, colour=WHITE, s=0.20):
    """A box seen at an angle with the volume in it. (u, z) is its lower left corner."""
    w, h, d = 2.0 * s, 0.75 * s, 0.38 * s
    v.stroke([(u, z), (u + w, z), (u + w, z + h), (u, z + h)], 0.008, colour, closed=True)
    v.stroke([(u, z + h), (u + d, z + h + d), (u + w + d, z + h + d), (u + w, z + h)], 0.008, colour)
    v.stroke([(u + w + d, z + h + d), (u + w + d, z + d), (u + w, z)], 0.008, colour)
    v.text(text, u + w / 2, z + 0.2 * h, 0.55 * h, colour)


def start(body, keeper, eleven, place, ink=WHITE):
    from liveries import Paint
    p = Paint(wagon.LAYOUT, body)
    inner.paint(p)
    for side in SIDES:
        v = p.view(side)
        # The left flap [1]
        writing.load_table(v, -5.02, 2.10, (("S", (40.0, 48.0, 58.0, 66.0)), ("120", (0.0,))), ink, 0.060)
        for a in (0.0, 0.10):
            v.text("*", -4.28 + a, 1.88, 0.13, ink, bold=0.01)
        writing.tare(v, -5.08, 1.62, 24000, 20, ink, 0.066)
        capacity(v, -4.52, 1.58, "75,0 m³", ink, 0.17)
        writing.span(v, -4.28, 1.44, 12.54, ink, 0.050)
        writing.number(v, -3.55, 1.68, keeper, eleven, "Falns", ink, 0.088)
        v.text("Heimatbf " + place, -3.55, 1.18, 0.060, ink, 0.0)
        v.text("Schüttgut", -3.55, 1.09, 0.060, ink, 0.0)
        # Below on the right flap
        writing.brake(v, 0.30, 0.95, colour=ink, size=0.050)
        v.text("Klappen vor dem Öffnen entriegeln", -1.75, 0.95, 0.055, ink, 0.0)
        writing.span(v, 3.75, 0.93, 7.50, ink, 0.050, inwards=True)
        writing.revision(v, 4.48, 1.03, ink, 0.046)
        for u in (-2.9, 2.9):
            writing.lifting(v, u, 0.90, ink, 0.060)
        for u in (-4.95, 4.95):
            writing.wire_warning(v, u, up(2.95), 0.20)
    for end in ("front", "rear"):
        e = p.view(end)
        for u in (-1.06, 1.06):
            writing.wire_warning(e, u, 1.72, 0.20)
    return p


def band(p, low, high, colour):
    """A band along both sides and round the ends, between two heights above the rails."""
    for side in SIDES:
        p.fill(side, lambda u, v: np.minimum(v - up(low), up(high) - v) + 0 * u, colour)
    for end in ("front", "rear"):
        p.fill(end, lambda u, v: np.minimum(v - wagon.end_way(low), wagon.end_way(high) - v) + 0 * u, colour)


def wb_cargo():
    p = start("#b3161b", "WBC", "37 80 6645 118", "Duisburg-Ruhrort Hafen")
    for side in SIDES:
        v = p.view(side)
        writing.wb(v, 1.50, 1.32, 0.74, WHITE)
        thick(v, "Cargo", 2.50, 1.32, 0.74, WHITE, 0.0)
    return p


def wagenkontor():
    sand = (0.88, 0.81, 0.62)
    p = start("#5a382b", "WKN", "37 80 6643 072", "Hamburg Hansaport")
    for side in SIDES:
        v = p.view(side)
        marks.gable(v, 1.00, 1.14, 0.94, sand, (0.353, 0.220, 0.169))
        thick(v, "Wagenkontor", 1.72, 1.66, 0.40, sand, 0.0)
        thick(v, "Nord", 1.72, 1.22, 0.40, sand, 0.0)
    return p


def railvanta():
    orange, light = (0.93, 0.42, 0.05), (0.90, 0.91, 0.90)
    p = start("#4c6272", "RVT", "37 80 6641 309", "Ingolstadt Nord")
    band(p, 3.67, 4.0, "#3a4c59")
    for side in SIDES:
        v = p.view(side)
        marks.chevrons(v, 0.58, 1.28, 0.62, (orange, orange, light))
        thick(v, "RAILVANTA", 1.66, 1.40, 0.50, light, 0.0)
    return p


LIVERIES = {"wb-cargo": wb_cargo, "wagenkontor-nord": wagenkontor, "railvanta": railvanta}
