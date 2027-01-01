"""Container wagon Sgns for 60 feet, with a 40 foot and a 20 foot container, with two tank containers, or empty.

[1] GATX, Bedienungsanleitung Sgns 60 ft, 2022: length 19.74 m, pivots 14.20 m, containers stand 1.155 m above the rails, 19.5 t empty, 90 t
at most. The heights and lengths of the frame and the places of the pins are measured in its drawing (5 mm for a pixel).
[2] ISO 668: containers are 6.058 or 12.192 m long, 2.438 m wide, and 2.591 or 2.896 m high (high cube). See containers.py.
Plates, flanges and everything between the girders are estimates after the drawings and photos in [1].
"""
import os
import sys

sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import brakes
import containers
import ends
from ends import CAST, STEEL, U, YELLOW, rail
from shapes import *
from textures import *

LENGTH, PIVOTS = 19.74, 14.20  # [1]
BEAM = LENGTH / 2 - ends.BUFFER_LENGTH  # 9.25, 18.5 m over the beams [1]
DECK, LOAD = 1.130, 1.155  # upper side of the girders, and where containers stand [1]
LOW, HIGH = 0.335, 0.900  # lower edge of the girders in the middle and over the bogies [1]
DEEP, SHALLOW = 3.52, 5.66  # where the slanting part begins and ends, from the middle [1]
WEB, IN, OUT = 1.095, 0.970, 1.215  # outer face of the web (estimate) and the flanges [1]
PIN_X = 1.1295  # half of 2.259 m, ISO 668
# Pins for 20, 30 and 40 foot containers: 5.853, 8.918 and 11.985 m apart, 0.279 m between two containers [1]
PINS = (0.1405, 1.680, 2.9265, 3.2055, 5.9925, 7.530, 9.0585)
RUST, EDGE = (0.085, 0.060, 0.045, 0.3), (0.16, 0.14, 0.12, 0.6)
P = "paint"

LAYOUT = Layout(4096)
LAYOUT.add("cargo_left", 8, 8, 18.4, 2.96, 220, -9.2, 4.08, LEFT)
LAYOUT.add("cargo_right", 8, 668, 18.4, 2.96, 220, -9.2, 4.08, RIGHT)
LAYOUT.add("left", 8, 1328, 18.56, 0.88, 218, -9.28, 1.17, LEFT)
LAYOUT.add("right", 8, 1528, 18.56, 0.88, 218, -9.28, 1.17, RIGHT)
LAYOUT.add("web_left", 8, 1728, 6.6, 0.86, 420, -3.3, 1.16, LEFT)  # the middle again, sharper, for the writing
LAYOUT.add("web_right", 8, 2097, 6.6, 0.86, 420, -3.3, 1.16, RIGHT)
LAYOUT.add("front", 2840, 1728, 2.6, 0.40, 400, -1.3, 1.24, FRONT)
LAYOUT.add("rear", 2840, 1896, 2.6, 0.40, 400, -1.3, 1.24, REAR)
LAYOUT.add("end_front", 8, 2466, 2.5, 2.96, 290, -1.25, 4.08, FRONT)
LAYOUT.add("end_rear", 741, 2466, 2.5, 2.96, 290, -1.25, 4.08, REAR)
LAYOUT.add("inner_front", 1474, 2466, 2.5, 2.96, 290, -1.25, 4.08, REAR)  # the ends towards the middle
LAYOUT.add("inner_rear", 2207, 2466, 2.5, 2.96, 290, -1.25, 4.08, FRONT)
LAYOUT.add("swatch", 2940, 2466, 8, 1, 64, 0, 1, LEFT)  # one plain colour for each square metre, see containers.plain
LAYOUT.add("roof", 8, 3332, 18.4, 2.5, 148, -9.2, 1.25, TOP)
LAYOUT.add("deck", 8, 3710, 18.6, 2.5, 148, -9.3, 1.25, TOP)


def under(y):
    """Lower edge of a girder."""
    return LOW + (HIGH - LOW) * min(max((abs(y) - DEEP) / (SHALLOW - DEEP), 0), 1)


def girder(m, s):
    """An I-beam, deep in the middle and low over the bogies, with pairs of ribs outside."""
    side = "left" if s > 0 else "right"
    at = [-BEAM, -SHALLOW, -DEEP, -3.28, 3.28, DEEP, SHALLOW, BEAM]
    for a, b in zip(at, at[1:]):
        name = f"web_{side}" if b == 3.28 else side
        for x, k, face in ((WEB, 1, name), (WEB - 0.012, -1, side + "*")):
            p = [V(s * x, a, under(a)), V(s * x, b, under(b)), V(s * x, b, DECK), V(s * x, a, DECK)]
            m.add(p if k * s > 0 else p[::-1], P, isl=face)
        # The lower flange
        for z, k in ((0.0, 1), (-0.020, -1)):
            p = [V(s * 1.0, a, under(a) + z), V(s * 1.0, b, under(b) + z), V(s * 1.195, b, under(b) + z), V(s * 1.195, a, under(a) + z)]
            m.add(p[::-1] if k * s > 0 else p, P, isl=side + "*")
        for x, k in ((1.195, 1), (1.0, -1)):
            p = [V(s * x, a, under(a) - 0.02), V(s * x, b, under(b) - 0.02), V(s * x, b, under(b)), V(s * x, a, under(a))]
            m.add(p if k * s > 0 else p[::-1], P, isl=side + "*")
    x0, x1 = sorted((s * IN, s * OUT))
    m.add([V(x0, -BEAM, DECK), V(x1, -BEAM, DECK), V(x1, BEAM, DECK), V(x0, BEAM, DECK)], P, isl="deck")
    m.box((x0, -BEAM, DECK - 0.022), (x1, BEAM, DECK), P, isl=side + "*", skip="+z")
    # Ribs outside below the pins and behind them, where the cross beams are
    for y in (3.28, 1.60, 0.21, 7.10):
        for d in (-1, 1):
            z = under(y)
            m.box((s * (WEB - 0.05), d * y - 0.006, z), (s * 1.195, d * y + 0.006, DECK - 0.022), P, isl=side + "*", skip="+z-z")


def plate(m, outline, holes=(), z=DECK - 0.002, t=0.014):
    """A level plate with cut-outs, seen from above and below."""
    sheet = Mesh()
    sheet.prism(outline, P, (0, 0, z - t), (1, 0, 0), (0, 1, 0), t, holes=holes, isl="deck*")
    sheet.faces = [(f[0], f[1], f[2], "deck" if f[1][0][2] > 0.9 else "deck*", *f[4:]) for f in sheet.faces]
    m.faces += sheet.faces


def web(m, a, b, z0, z1=DECK - 0.016, t=0.012):
    """An upright plate along a line from a to b (x, y)."""
    a, b = np.array(a, float), np.array(b, float)
    n = unit(np.array([b[1] - a[1], a[0] - b[0]])) * t / 2
    m.prism([tuple(a + n), tuple(b + n), tuple(b - n), tuple(a - n)], P, (0, 0, z0), (1, 0, 0), (0, 1, 0), z1 - z0, isl="deck*")


def end(m):
    """Between the girders at the end at +Y: draft sill, bolster, struts behind the buffers, and the plates that lead the forces outwards."""
    mirror = lambda p: [(-x, y) for x, y in p]
    cut = [rounded([(0.965, 7.28), (0.965, 9.00), (0.90, 9.00), (0.34, 8.10), (0.34, 7.28)], [0.08, 0.02, 0.05, 0.12, 0.10], 3),
           rounded([(0.35, 9.10), (0.35, 8.52), (0.66, 9.02), (0.66, 9.10)], 0.04, 2),
           rounded([(0.965, 6.92), (0.965, 5.98), (0.20, 5.98), (0.20, 6.72), (0.32, 6.92)], [0.08, 0.02, 0.02, 0.10, 0.10], 3)]
    curve = [(0.19, 5.60), (0.50, 5.26), (0.76, 4.96), (0.90, 4.76), (0.97, 4.50)]
    plate(m, [(-0.97, BEAM), (0.97, BEAM)] + curve[::-1] + mirror(curve), cut + [mirror(c) for c in cut])
    for s in (-1, 1):
        web(m, (s * 0.31, BEAM), (s * 0.31, 7.26), 0.955)
        web(m, (s * 0.18, 6.94), (s * 0.18, 5.60), 0.955)
        web(m, (s * 0.90, 9.05), (s * 0.34, 8.14), 0.985)
        web(m, (s * 0.18, 5.60), (s * 0.965, 4.60), 0.955)
    m.box((-1.08, 6.95, 0.955), (1.08, 7.25, DECK - 0.016), P, isl="deck*", skip="-x+x+z")
    m.cyl((0, 7.10, 0.925), (0, 7.10, 0.96), 0.20, U, 14, tint=CAST)
    # The beam at the end is higher than the girders, so that no container slides over it [1]
    m.box((-1.215, BEAM - 0.020, 0.885), (1.215, BEAM, 1.225), P, isl="rear*", skip="+y")
    m.add([V(1.215, BEAM, 0.885), V(-1.215, BEAM, 0.885), V(-1.215, BEAM, 1.225), V(1.215, BEAM, 1.225)], P, isl="rear")


def beams(m):
    """Cross beams in the middle; the pipes go through between them and the brake."""
    for y, w, low in ((3.28, 0.10, 0.42), (1.60, 0.10, 0.86), (0.0, 0.34, 0.90)):
        for d in ((-1, 1) if y else (1,)):
            t = d * y
            m.add([V(-IN, t - w, DECK - 0.002), V(IN, t - w, DECK - 0.002), V(IN, t + w, DECK - 0.002), V(-IN, t + w, DECK - 0.002)], P, isl="deck")
            m.box((-IN, t - w, DECK - 0.016), (IN, t + w, DECK - 0.002), P, isl="deck*", skip="+z-x+x")
            if y:
                # The deep ones have an opening for rods and pipes
                m.prism([(-1.085, low), (1.085, low), (1.085, DECK - 0.016), (-1.085, DECK - 0.016)], P, (0, t + 0.006, 0), (1, 0, 0), (0, 0, 1), 0.012,
                        holes=[rect(-0.72, 0.56, 0.72, 0.97, 0.10, 3)] if low < 0.5 else (), isl="deck*")
                m.box((-1.085, t - 0.06, low - 0.014), (1.085, t + 0.06, low), P, isl="deck*", skip="-x+x")
            else:
                for a in (-1, 1):
                    m.box((-1.085, a * 0.15 - 0.006, low), (1.085, a * 0.15 + 0.006, DECK - 0.016), P, isl="deck*", skip="-x+x+z")
    for y in (-4.20, 4.20):
        m.cyl((-1.085, y, 0.80), (1.085, y, 0.80), 0.045, U, 8, caps=False, tint=CAST)


def pin(m, s, y, up):
    """A folding pin for a corner casting: standing on the girder, or hanging down outside with its pin inwards."""
    hinge = V(s * 1.240, y, DECK + 0.004)
    half = Mesh()
    # In the plane across the wagon, from the hinge inwards and upwards
    half.box((-0.205, -0.075, LOAD - 0.018 - hinge[2]), (-0.005, 0.075, LOAD - hinge[2]), U, tint=RUST)
    c, z = -(1.240 - PIN_X), LOAD - hinge[2]
    half.lathe([(0.046, 0), (0.046, 0.050), (0.018, 0.098), (0, 0.098)], U, (c, 0, z), (0, 0, 1), 4, tint=EDGE, start=math.pi / 4)
    turned = Matrix.Identity(4) if up else Matrix.Rotation(math.radians(-90), 4, "Y")
    place = Matrix.Translation(hinge) @ (MIRROR_X if s < 0 else Matrix.Identity(4)) @ turned
    m.extend(half, place)
    m.cyl(hinge - V(0, 0.105, 0), hinge + V(0, 0.105, 0), 0.015, U, 5, caps=False, tint=RUST)
    for a in (-1, 1):
        m.box((s * 1.10, y + a * 0.088 - 0.008, DECK), (s * 1.245, y + a * 0.088 + 0.008, DECK + 0.014), U, tint=RUST, skip="-z")


def pins(m, used=None):
    """All of them stand up on an empty wagon, as the manual wants it [1]; else only those below the containers."""
    for s in (-1, 1):
        for y in PINS:
            for d in (-1, 1):
                pin(m, s, d * y, used is None or round(d * y, 4) in used)


def shunter(m, s, y):
    """The tall handle at one corner of each end, that folds down for the crane [1]."""
    x, y = s * 1.165, y + 0.045
    m.box((x - 0.05, y - 0.045, 0.90), (x + 0.05, y - 0.03, 1.20), U, tint=CAST)
    m.cyl((x, y, 0.72), (x, y, 1.26), 0.032, U, 8, tint=CAST)
    m.cyl((x, y, 1.26), (x, y, 1.48), 0.020, U, 8, tint=CAST)
    loop = [V(a, y, b) for a, b in rounded([(x - 0.085, 1.47), (x + 0.085, 1.47), (x + 0.085, 2.12), (x - 0.085, 2.12)], 0.06, 2)]
    m.tube(loop, 0.014, U, 6, closed=True, tint=YELLOW)


def equipment(m):
    """The brake between the girders, with levers at both sides."""
    z = 0.64
    brakes.tank(m, (-0.55, -1.35, z), (-0.55, -0.15, z))
    brakes.tank(m, (0.62, 0.55, z), (0.62, 1.15, z), 0.14)
    brakes.cylinder(m, (0.05, -1.2, z))
    brakes.valve(m, (0.60, -0.25, z))
    m.cyl((0.05, -0.25, z), (0.05, 5.9, z), 0.022, U, 6, tint=CAST)
    m.cyl((-0.25, -5.9, z), (-0.25, 2.9, z), 0.022, U, 6, tint=CAST)
    m.box((-0.30, 1.02, z - 0.012), (0.10, 1.09, z + 0.012), U, tint=CAST)
    # Brackets that carry the reservoirs, hung from the cross beams
    for x, y0, y1, r in ((-0.55, -1.15, -0.35, 0.17), (0.62, 0.68, 1.02, 0.14)):
        for y in (y0, y1):
            m.box((x - r - 0.02, y - 0.02, z), (x - r, y + 0.02, 0.93), U, tint=CAST)
            m.box((x + r, y - 0.02, z), (x + r + 0.02, y + 0.02, 0.93), U, tint=CAST)
    for x in (-0.73, -0.37, 0.05, 0.47, 0.77):
        m.box((x - 0.025, -1.60, 0.925), (x + 0.025, 1.60, 0.945), U, tint=CAST)
    m.box((0.02, -1.0, z + 0.15), (0.08, -0.9, 0.93), U, tint=CAST)
    m.box((0.57, -0.28, z + 0.10), (0.63, -0.22, 0.93), U, tint=CAST)
    # The pipe passes above the axles
    m.cyl((0.40, -BEAM + 0.01, 0.91), (0.40, BEAM - 0.01, 0.91), 0.020, U, 6, caps=False, tint=CAST)
    for s in (-1, 1):
        brakes.changeover(m, s, -s * 0.78, x=WEB + 0.022, z=0.66)
        brakes.handwheel(m, s, -s * 3.66, x=WEB + 0.10, z=0.79, r=0.19)


def frame(m):
    def one(e):
        for s in (-1, 1):
            ends.buffer(e, s, LENGTH / 2)
            ends.hose(e, s, BEAM)
            ends.lamp_bracket(e, s, BEAM, 0.56, 1.11)
            ends.corner(e, s, BEAM)
        ends.coupling(e, BEAM)
        for z in (0.955, 1.150):
            e.box((-0.27, BEAM, z - 0.035), (0.27, BEAM + 0.022, z + 0.035), U, tint=CAST)
            for a in (-0.23, 0.23):
                ends.bolt(e, (a, BEAM + 0.022, z), (0, 1, 0))
        shunter(e, 1, BEAM)
        end(e)
    half = Mesh()
    one(half)
    m.extend(half)
    turned = Mesh().extend(half, TURN)
    turned.faces = [(f[0], f[1], f[2], f[3].replace("rear", "front") if f[3] else None, *f[4:]) for f in turned.faces]
    m.extend(turned)
    for s in (-1, 1):
        girder(m, s)
        for y in (-5.15, 5.15):
            ends.tow_hook(m, s, y, x=WEB, z=0.95)
    beams(m)
    equipment(m)


def empty(m):
    containers.cargo = "none"
    frame(m)
    pins(m)


def loaded(m):
    """A 40 foot high cube with its doors at the front, and a 20 foot container with its doors towards the middle."""
    containers.cargo = "boxes"
    frame(m)
    pins(m, {-9.0585, 2.9265, 3.2055, 9.0585})
    containers.box(m, -9.161, 3.031, 2.896, LOAD, ("end_front", True), (None, False))
    containers.box(m, 3.103, 9.161, 2.591, LOAD, (None, False), ("end_rear", False))


def tanks(m):
    containers.cargo = "tanks"
    frame(m)
    pins(m, {-9.0585, -3.2055, 3.2055, 9.0585})
    containers.tank(m, -6.132, LOAD, "end_front", "inner_front")
    containers.tank(m, 6.132, LOAD, "inner_rear", "end_rear")


def relief():
    r = Relief(LAYOUT)
    for s in ("left", "right"):
        for u in (-8.25, -5.66, 5.66, 8.25):
            r.line(s, (u, 0.3), (u, 1.17), 0.010, 0.002)
    containers.relief(r)
    return r


MODELS = {"container-wagon": loaded, "container-wagon-empty": empty, "container-wagon-tanks": tanks}
from paints import LIVERIES, VEHICLES  # noqa: E402 - needs LAYOUT
