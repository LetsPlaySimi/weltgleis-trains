"""Self-unloading bulk wagon, type Falns, 75 m3: with iron ore, with coal, and empty.

[1] Rail Cargo, data sheet "Falns-x I 6636", 2024: 12.54 m over the buffers, pivots 7.50 m apart, 4.00 m high, 75 m3. All outlines are measured
    in its drawing (9.6 mm for a pixel), colours and small parts in its photo, which is square to the side.
[2] DB Cargo, catalogue of wagons, Falns 121: how the body is made (saddle of 49 degrees, wall and saddle across in the middle, four flaps,
    closed by hydraulics), and the masses. That wagon is a similar, later one with 90 m3.
[3] Photos of Falns wagons on flickr: ends, hinges, latches.
Estimates: the thickness of all sheets, everything below the floor, and what one sees inside.
"""
import os
import re
import sys

sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import brakes
import ends
from ends import CAST, DARK, STEEL, U, YELLOW, rail
from shapes import *
from textures import *

LENGTH, PIVOTS = 12.54, 7.50  # [1]
BEAM = LENGTH / 2 - ends.BUFFER_LENGTH
# The cross-section as (x, z): the body above the belt, and a flap [1]
BODY = np.array([(1.320, 2.43), (1.527, 2.877), (1.527, 3.285), (1.285, 3.67), (0.975, 4.00)])
FLAP = np.array([(1.470, 0.77), (1.520, 0.84), (1.520, 2.25), (1.420, 2.37)])
FLAP_Y = 0.18, 5.25  # [1]
RIBS = 0.45, 1.90, 3.39, 4.87  # [1]
# The edge of the end as y over z: it leans outwards, and back again at the top [1]
EDGE_Z, EDGE_Y = (2.43, 3.67, 4.00), (5.10, 5.75, 5.48)
SHEET = 0.05  # from the outside to the inside
INNER = np.array([(1.46, 1.00), (1.46, 2.30)] + [(x - SHEET, z) for x, z in BODY])
FOOT, RIDGE = (1.34, 1.04), 2.53  # the saddle, 48 degrees: between [1], from its volume, and [2]
CROSS = (0.24, 2.72, 3.28)  # the saddle across in the middle: half its width, where it begins to lean, its top [1]
LOWER = 5.01  # the wall of the end below the belt
GREY, GREEN = (0.050, 0.046, 0.044), (0.030, 0.16, 0.075)
P = "paint"

edge = lambda z: np.interp(z, EDGE_Z, EDGE_Y)
half_width = lambda z: np.interp(z, BODY[:, 1], BODY[:, 0])
inner_width = lambda z: np.interp(z, INNER[:, 1], INNER[:, 0])
inner_end = lambda z: np.interp(z, (1.0, 2.43, 2.431, 3.67, 4.0), (LOWER - 0.04, LOWER - 0.04, 4.97, 5.62, 5.43))


# ---- Where faces lie in `paint`. Sides and ends are unrolled along their folds; on the flap, height above the rails is the same as in space.

def unroll(line, zero):
    """Height -> way along a folded line of (x, z), which equals the height at `zero`."""
    line = np.asarray(line, float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    return lambda z: np.interp(z, line[:, 1], way) - np.interp(zero, line[:, 1], way) + zero


side_way = unroll([(1.47, 0.60), *FLAP, *BODY], 1.5)
end_way = unroll([(LOWER, 0.60), (5.10, 2.43), (5.75, 3.67), (5.48, 4.0)], 1.0)
in_way = unroll(INNER, 2.0)
SIDE = lambda s, way: lambda p: np.stack([s * p[:, 1], way(p[:, 2])], 1)
END = lambda s, way: lambda p: np.stack([s * p[:, 0], way(p[:, 2])], 1)
LAYOUT = Layout(4096)
for i, (n, s) in enumerate((("left", 1), ("right", -1))):
    LAYOUT.add(n, 8, 8 + 980 * i, 11.60, 3.62, 270, -5.80, 4.35, SIDE(s, side_way))
    LAYOUT.add("in_" + n, 8, 1972 + 400 * i, 11.40, 3.55, 110, -5.70, 4.36, SIDE(s, in_way))
for i, (n, s) in enumerate((("front", 1), ("rear", -1))):
    LAYOUT.add(n, 3160, 8 + 1034 * i, 3.14, 3.55, 290, -1.57, 4.30, END(s, end_way))
    LAYOUT.add("in_" + n, 1290 + 360 * i, 1972, 3.14, 3.45, 110, -1.57, 4.36, END(-s, in_way))
    LAYOUT.add("part_" + n, 1290 + 360 * i, 2372, 3.14, 3.45, 110, -1.57, 4.36, END(s, in_way))
LAYOUT.add("saddle", 2020, 2068, 10.2, 4.4, 110, -5.1, 2.20, lambda p: np.stack([p[:, 1], p[:, 0] * 1.49], 1))
INSIDE = [n for n in LAYOUT.regions if n.startswith(("in_", "part_")) or n == "saddle"]


# ---- A quarter of the wagon, x > 0 and y > 0. What is at its edges is mirrored and turned.

def put(m, pts, out, mat=P, isl=None, tint=None):
    """A flat face that looks towards `out`."""
    pts = np.array(pts, float)
    m.add(pts if newell(pts) @ np.array(out, float) > 0 else pts[::-1], mat, isl=isl, tint=tint)


def profile_y(m, poly, y, t, mat=P, isl=None, tint=None):
    """A plate with its outline in x and z, from y to y + t."""
    m.prism(poly, mat, (0, y + t, 0), (1, 0, 0), (0, 0, 1), t, isl=isl, tint=tint)


def hopper(m):
    """The upper part: folded sides that stand out a little over the end wall, and its steel inside."""
    for (x0, z0), (x1, z1) in zip(BODY, BODY[1:]):
        out = (z1 - z0, 0, x0 - x1)
        e0, e1 = edge(z0), edge(z1)
        put(m, [(x0, 0, z0), (x0, e0, z0), (x1, e1, z1), (x1, 0, z1)], out, isl="left")
        if z1 < 3.7:  # the flange at the end
            a, b = V(x0 - 0.012, e0, z0), V(x1 - 0.012, e1, z1)
            put(m, [a, a - (0, 0.09, 0), b - (0, 0.09, 0), b], (-out[0], 0, -out[2]), isl="left*")
            put(m, [a, b, (x1, e1, z1), (x0, e0, z0)], (0, 1, 0), isl="left*")
            put(m, [(0, e0 - 0.09, z0), (x0, e0 - 0.09, z0), (x1, e1 - 0.09, z1), (0, e1 - 0.09, z1)], (0, 1, -0.5), isl="rear")
    (x0, z0), (x1, z1) = BODY[3:]
    put(m, [(0, edge(z0), z0), (x0, edge(z0), z0), (x1, edge(z1), z1), (0, edge(z1), z1)], (0, 1, 0.5), isl="rear")
    put(m, [(0, edge(z0) - 0.09, z0), (x0, edge(z0) - 0.09, z0), (x0, edge(z0), z0), (0, edge(z0), z0)], (0, 0, -1), isl="rear*")
    # The edge at the top, and the inside
    top, i, e = BODY[-1, 0], INNER[-1, 0], inner_end(4.0)
    put(m, [(i, 0, 4), (top, 0, 4), (top, edge(4.0), 4), (i, e, 4)], (0, 0, 1), isl="left*")
    put(m, [(0, e, 4), (i, e, 4), (top, edge(4.0), 4), (0, edge(4.0), 4)], (0, 0, 1), isl="rear*")
    for (x0, z0), (x1, z1) in zip(INNER, INNER[1:]):
        y0, y1 = inner_end(z0 + 0.002 * (z0 == 2.43)), inner_end(z1)
        put(m, [(x0, 0, z0), (x0, y0, z0), (x1, y1, z1), (x1, 0, z1)], (z0 - z1, 0, x1 - x0), isl="in_left")
        if z0 > 2.4:
            put(m, [(0, y0, z0), (x0, y0, z0), (x1, y1, z1), (0, y1, z1)], (0, -1, 0), isl="in_rear")
    low = [(0.09, 2.43), FOOT, (1.46, 1.00), (1.46, 2.30), (1.27, 2.43)]
    put(m, [(x, LOWER - 0.04, z) for x, z in low], (0, -1, 0), isl="in_rear")
    # The saddle with a strip to the edge of the flap, from above and from below
    line = [(0, RIDGE), FOOT, (1.46, 1.00)]
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        put(m, [(x0, 0, z0), (x1, 0, z1), (x1, LOWER, z1), (x0, LOWER, z0)], (0, 0, 1), isl="saddle")
        put(m, [(x0, 0, z0 - 0.02), (x1, 0, z1 - 0.02), (x1, LOWER, z1 - 0.02), (x0, LOWER, z0 - 0.02)], (0, 0, -1), U, tint=GREY)
    # The saddle and the wall across
    w, z0, z1 = CROSS
    put(m, [(0, w, RIDGE), (FOOT[0], w, FOOT[1]), (1.46, w, 1.0), (1.46, w, 2.30), (1.27, w, 2.43), (inner_width(z0), w, z0), (0, w, z0)], (0, 1, 0), isl="part_rear")
    for a, ya, b, yb in ((z0, w, 2.877, w * 0.72), (2.877, w * 0.72, z1, 0.012), (z1, 0.012, 3.67, 0.012), (3.67, 0.012, 4.0, 0.012)):
        put(m, [(0, ya, a), (inner_width(a), ya, a), (inner_width(b), yb, b), (0, yb, b)], (0, 1, 0.3), isl="part_rear")
    m.box((0, 0, 3.94), (i, 0.035, 4.0), P, isl="left*", skip="-x-y+x")


def flap(m):
    """One of the four long flaps, hanging on hinges at the belt."""
    a, b = FLAP_Y
    for (x0, z0), (x1, z1) in zip(FLAP, FLAP[1:]):
        put(m, [(x0, a, z0), (x0, b, z0), (x1, b, z1), (x1, a, z1)], (z1 - z0, 0, x0 - x1), isl="left")
    for y, o in ((a, -1), (b, 1)):
        put(m, [(x, y, z) for x, z in [*FLAP, (1.40, 2.32), (1.465, 2.24), (1.465, 0.85), (1.42, 0.78)]], (0, o, 0), isl="left*")
    put(m, [(1.42, a, 0.78), (1.47, a, 0.77), (1.47, b, 0.77), (1.42, b, 0.78)], (0, 0, -1), isl="left*")
    put(m, [(1.42, a, 0.78), (1.465, a, 0.85), (1.465, b, 0.85), (1.42, b, 0.78)], (-1, 0, 0.5), U, tint=GREY)
    put(m, [(1.465, a, 0.85), (1.465, a, 1.0), (1.465, b, 1.0), (1.465, b, 0.85)], (-1, 0, 0), U, tint=GREY)
    for y in RIBS:
        profile_y(m, [(1.33, 2.44), (1.505, 2.44), (1.525, 2.86)], y - 0.025, 0.05, isl="left*")
        profile_y(m, [(1.43, 2.39), (1.505, 2.39), (1.552, 2.31), (1.545, 2.20), (1.515, 2.17), (1.50, 2.24)], y - 0.03, 0.06, isl="left*")
        m.cyl((1.535, y - 0.045, 2.27), (1.535, y + 0.045, 2.27), 0.018, U, 6, tint=STEEL)
    for y in (1.18, 2.65, 4.13):
        ends.bolt(m, (1.50, y, 2.275), (1, 0, 0.8), 0.022, 0.02, CAST)
    # Below it: a shaft that turns hooks under the edge [3]
    m.cyl((1.30, 0.22, 0.815), (1.30, 5.22, 0.815), 0.024, U, 6, tint=CAST)
    for y in (0.75, 2.65, 4.75):
        profile_y(m, [(1.265, 0.87), (1.335, 0.87), (1.50, 0.762), (1.525, 0.79), (1.525, 0.72), (1.42, 0.715), (1.265, 0.78)], y - 0.016, 0.032, U, tint=CAST)


def frame(m):
    """The belt, the wall of the end with its posts, and the frame down to the buffers."""
    m.box((1.335, 0, 2.385), (1.515, 5.40, 2.45), P, isl="left*", skip="-y")
    m.box((0, 5.02, 2.385), (1.335, 5.40, 2.45), P, isl="rear*", skip="-x+x")
    profile_y(m, [(0, 2.02), (0.25, 2.02), (0.62, 1.20), (1.30, 1.20), (1.30, 2.43), (0, 2.43)], LOWER - 0.012, 0.012, isl="rear*")
    put(m, [(x, LOWER + 0.001, z) for x, z in ((0, 2.02), (0.25, 2.02), (0.62, 1.20), (1.30, 1.20), (1.30, 2.40), (0, 2.40))], (0, 1, 0), isl="rear")
    # Corner: a sheet up to the edge of the side, the post, and the sheet between post and wall
    m.prism([(5.05, 2.44), (5.39, 2.44), (5.26, 2.74)], P, (1.385, 0, 0), (0, 1, 0), (0, 0, 1), 0.012, isl="left*")
    m.box((1.27, 5.26, 0.86), (1.43, 5.40, 2.385), P, isl="rear*", bevel=0.012, skip="+z")
    m.box((1.27, LOWER - 0.01, 1.04), (1.285, 5.30, 2.385), P, isl="rear*", skip="+z-y+y")
    put(m, [(1.27, LOWER, 0.95), (1.464, LOWER, 0.95), (1.464, LOWER, 2.385), (1.27, LOWER, 2.385)], (0, 1, 0), isl="rear*")
    # Ribs of the end wall
    e = lambda z, d: (edge(z) - d, z)
    m.prism([e(2.45, 0.09), (5.22, 2.45), e(2.80, 0.005), e(3.672, 0.005), e(3.672, 0.09)], P, (0.765, 0, 0), (0, 1, 0), (0, 0, 1), 0.07, isl="rear*")
    m.prism([(LOWER, 1.21), (5.24, 1.21), (5.13, 1.55), (5.13, 2.30), (5.20, 2.385), (LOWER, 2.385)], P, (0.770, 0, 0), (0, 1, 0), (0, 0, 1), 0.06, isl="rear*")
    # Floor behind the buffers, its beam, and plates that stand below
    m.box((0, LOWER - 0.01, 1.195), (1.25, BEAM - 0.02, 1.215), P, isl="rear*", skip="-x-y+y")
    m.box((0, BEAM - 0.02, 0.88), (1.25, BEAM, 1.25), P, isl="rear*", skip="-x+y")
    put(m, [(0, BEAM, 0.88), (1.25, BEAM, 0.88), (1.25, BEAM, 1.25), (0, BEAM, 1.25)], (0, 1, 0), isl="rear")
    m.prism([(LOWER, 1.02), (BEAM - 0.02, 0.89), (BEAM - 0.02, 1.245), (LOWER, 1.30)], P, (1.235, 0, 0), (0, 1, 0), (0, 0, 1), 0.015, isl="rear*")
    m.box((0.18, 3.9, 0.96), (0.30, BEAM - 0.02, 1.195), U, tint=GREY, skip="+y+z")
    m.box((1.22, 0, 0.86), (1.34, 5.26, 1.03), U, tint=GREY, skip="-y")
    # Beams across: the one on the bogie with a plate up to the ridge, and small ones that carry the brake
    m.box((0, PIVOTS / 2 - 0.30, 0.93), (1.22, PIVOTS / 2 + 0.30, 1.03), U, tint=GREY, skip="-x+x")
    for y in (PIVOTS / 2, 1.1):
        profile_y(m, [(0, 1.0), (1.30, 1.0), (1.30, 1.04), (0, 2.49)], y - 0.006, 0.012, U, tint=GREY)
    for y in (0.40, 0.75, 1.10, 2.40):
        m.box((0, y - 0.04, 0.95), (1.22, y + 0.04, 1.03), U, tint=GREY, skip="-x+x")


def mechanism(m):
    """Levers that hold the flap at its ends, and what one sees in the gap between two flaps."""
    arm = rounded([(1.02, 1.17), (1.14, 1.21), (1.33, 1.04), (1.50, 0.89), (1.49, 0.80), (1.41, 0.80), (1.22, 0.93), (1.03, 1.06)], [0.04, 0.05, 0.1, 0.04, 0.04, 0.04, 0.1, 0.04], 2)
    profile_y(m, arm, 5.415, 0.035, U, tint=CAST)
    m.cyl((1.10, 5.00, 1.12), (1.10, 5.475, 1.12), 0.040, U, 8, tint=CAST)
    m.cyl((1.45, 5.24, 0.85), (1.45, 5.475, 0.85), 0.030, U, 8, tint=STEEL)
    # The sheet in the gap, and posts beside it
    put(m, [(1.355, 0, 1.0), (1.355, 0.25, 1.0), (1.355, 0.25, 2.385), (1.355, 0, 2.385)], (1, 0, 0), isl="left*")
    m.box((1.355, 0, 0.98), (1.46, 0.165, 1.19), P, isl="left*", skip="-x-y")
    m.box((1.355, 0.12, 1.19), (1.43, 0.15, 2.385), P, isl="left*", skip="-x-z+z")
    # A rocker that pulls at the edge of the flap
    m.box((1.385, 0.02, 1.245), (1.425, 0.215, 1.30), U, tint=CAST)
    m.cyl((1.37, 0.155, 1.272), (1.475, 0.155, 1.272), 0.032, U, 8, tint=CAST)
    # Corner: step, handle beside the flap, handle below the buffer
    m.box((1.25, 5.53, 0.60), (1.27, 5.59, 1.20), U, tint=CAST)
    m.box((1.25, 5.50, 0.60), (1.52, 5.92, 0.625), U, tint=YELLOW)
    rail(m, [(1.36, 5.39, 1.48), (1.36, 5.55, 1.48), (1.36, 5.55, 2.34), (1.36, 5.39, 2.34)], 0.014, YELLOW, 0.08)
    rail(m, [(0.56, BEAM - 0.01, 0.90), (0.56, BEAM + 0.22, 0.84), (1.16, BEAM + 0.22, 0.84), (1.16, BEAM - 0.01, 0.90)], 0.013, YELLOW, 0.07)
    ends.tow_hook(m, 1, 1.75, 1.335, 0.875)


def copy(m, one, matrix, names):
    """A mirrored or turned copy, whose faces belong to the other sides."""
    other = Mesh().extend(one, matrix)
    other.faces = [(*f[:3], f[3] and re.sub("|".join(names), lambda k: names[k[0]], f[3]), *f[4:]) for f in other.faces]
    m.extend(other)


# ---- The rest

def grating(m, x0, x1, y0, y1, z, bars):
    """Strips along X in a frame; z is its top."""
    tint = (0.30, 0.31, 0.32, 0.5)
    for i in range(bars):
        a = y0 + (y1 - y0) * (i + 0.3) / bars
        m.box((x0, a, z - 0.022), (x1, a + (y1 - y0) / bars * 0.45, z), U, tint=tint, skip="-x+x-z")
    for y in (y0, y1 - 0.015):
        m.box((x0, y, z - 0.05), (x1, y + 0.015, z + 0.003), U, tint=tint)
    for x in (x0, x1 - 0.015):
        m.box((x, y0, z - 0.05), (x + 0.015, y1, z + 0.003), U, tint=tint)


def platform(m):
    """Only at the front: the platform with its handrail, the crank of the parking brake, and the wheel that moves the flaps by hand [1]."""
    grating(m, -1.25, 1.25, -6.03, -5.46, 1.372, 9)
    for x in (-1.02, -0.50, 0.50, 1.02):
        m.prism([(-5.64, 1.245), (-5.64, 1.325), (-6.02, 1.325), (-6.02, 1.30)], P, (x - 0.008, 0, 0), (0, 1, 0), (0, 0, 1), 0.016, isl="front*")
        m.box((x - 0.02, -5.64, 1.21), (x + 0.02, -5.47, 1.325), P, isl="front*")
    # Handrail: its posts bend outwards at the height of the knees
    for s in (-1, 1):
        m.cyl((s * 0.62, -6.0, 1.34), (s * 0.62, -6.0, 1.80), 0.014, U, 6, caps=False, tint=YELLOW)
        m.box((s * 1.25, -5.98, 0.975), (s * 1.52, -5.52, 1.0), U, tint=YELLOW)
        m.box((s * 1.25, -5.76, 0.60), (s * 1.27, -5.70, 1.33), U, tint=CAST)
        rail(m, [(s * 1.23, -5.50, 1.36), (s * 1.23, -5.50, 2.10), (s * 1.23, -5.96, 2.10)], 0.014, YELLOW, 0.12)
    rail(m, [(-1.22, -6.0, 1.34), (-1.22, -6.0, 1.75), (-1.22, -5.94, 2.0), (-1.22, -5.94, 2.37), (1.22, -5.94, 2.37), (1.22, -5.94, 2.0), (1.22, -6.0, 1.75), (1.22, -6.0, 1.34)], 0.018, YELLOW, 0.12)
    m.cyl((-1.22, -6.0, 1.79), (1.22, -6.0, 1.79), 0.014, U, 6, caps=False, tint=YELLOW)
    # Crank of the brake
    x, y = -0.676, -5.86
    m.cyl((x, y, 1.10), (x, y, 2.56), 0.018, U, 7, tint=CAST)
    m.cyl((x, y, 2.10), (x, y, 2.22), 0.035, U, 8, tint=CAST)
    m.cyl((x, y - 0.14, 2.16), (x, y, 2.16), 0.016, U, 6, caps=False, tint=CAST)
    m.box((x - 0.26, y - 0.016, 2.55), (x + 0.24, y + 0.016, 2.575), U, tint=CAST)
    m.cyl((x + 0.22, y, 2.56), (x + 0.22, y, 2.70), 0.018, U, 7, tint=YELLOW)
    # Pedestal, gear and wheel
    m.box((-0.30, -5.36, 1.215), (0.30, -5.03, 1.86), P, 0.02, isl="front*")
    m.box((-0.78, -5.20, 1.84), (0.78, -5.02, 1.94), P, isl="front*")
    c, r = V(0, -5.44, 2.03), 0.42
    m.box((-0.12, -5.32, 1.84), (0.12, -5.02, 2.16), P, 0.02, isl="front*")
    m.cyl(c + V(0, 0.15, 0), c - V(0, 0.04, 0), 0.045, U, 10, tint=CAST)
    m.tube([c + V(r * math.cos(t), 0, r * math.sin(t)) for t in np.arange(24) * math.pi / 12], 0.016, U, 5, closed=True, tint=YELLOW)
    for t in np.arange(5) * 2 * math.pi / 5 + math.pi / 2:
        m.cyl(c, c + V(r * math.cos(t), 0, r * math.sin(t)), 0.012, U, 5, caps=False, tint=YELLOW)


def plates(m, s):
    """The holder for papers with its net on the flap, at the left as one looks at it, and the cylinder in the gap [1]."""
    y, x = -s * 4.92, 1.52
    a, b, lo, hi = y - 0.185, y + 0.185, 0.90, 1.345
    at = lambda d, p, q: (s * (x + d), p, q)
    m.box(at(-0.002, a, lo), at(0.006, b, hi), U, tint=(0.014, 0.014, 0.015), skip="-x" if s > 0 else "+x")
    for p0, q0, p1, q1 in ((a, lo, b, lo + 0.025), (a, hi - 0.025, b, hi), (a, lo, a + 0.025, hi), (b - 0.025, lo, b, hi)):
        m.box(at(0, p0, q0), at(0.032, p1, q1), P, isl=("left" if s > 0 else "right") + "*")
    for k in range(1, 7):
        p = a + (b - a) * k / 7
        m.box(at(0.018, p - 0.003, lo + 0.02), at(0.022, p + 0.003, hi - 0.02), U, tint=CAST, skip="-z+z")
        q = lo + (hi - lo) * k / 7
        m.box(at(0.018, a + 0.02, q - 0.003), at(0.022, b - 0.02, q + 0.003), U, tint=CAST, skip="-y+y")
    o = V(s * 1.415, 0, 0)
    m.cyl(o + V(0, 0, 1.52), o + V(0, 0, 2.02), 0.055, U, 10, tint=GREEN)
    m.cyl(o + V(0, 0, 1.24), o + V(0, 0, 1.52), 0.024, U, 8, tint=STEEL)
    m.cyl(o + V(0, 0, 2.02), o + V(0, 0, 2.14), 0.030, U, 8, tint=GREEN)
    m.box(o + V(-0.06, -0.12, 2.10), o + V(0.02, 0.12, 2.16), U, tint=CAST)


def brake(m):
    brakes.equipment(m, LENGTH)
    for x, y, z in ((-0.55, -1.10, 0.87), (-0.55, -0.40, 0.87), (0.62, 0.75, 0.84), (0.62, 1.04, 0.84), (0.60, -0.40, 0.77), (0.05, -1.10, 0.88), (0.05, -0.75, 0.73), (0.05, 1.10, 0.72)):
        m.box((x - 0.03, y - 0.025, z), (x + 0.03, y + 0.025, 0.96), U, tint=GREY)
    for s in (-1, 1):
        m.box((s * 1.17, -s * 0.9 - 0.10, 0.84), (s * 1.23, -s * 0.9 + 0.10, 0.92), U, tint=GREY)


def empty(m):
    quarter, half = Mesh(), Mesh()
    for part in (hopper, flap, frame, mechanism):
        part(quarter)
    half.extend(quarter)
    copy(half, quarter, MIRROR_X, {"left": "right", "right": "left"})
    for s in (-1, 1):
        ends.buffer(half, s, LENGTH / 2)
        ends.hose(half, s, BEAM)
        ends.lamp_bracket(half, s, BEAM, 1.17, 1.24)
    ends.coupling(half, BEAM)
    half.box((-0.24, BEAM, 0.90), (0.24, BEAM + 0.03, 1.20), U, tint=CAST)
    m.extend(half)
    copy(m, half, TURN, {"left": "right", "right": "left", "rear": "front", "front": "rear"})
    platform(m)
    for s in (-1, 1):
        plates(m, s)
    brake(m)


def ore(m):
    empty(m)
    heaps.ore(m)


def coal(m):
    empty(m)
    heaps.coal(m)


def relief():
    """Joints between the sheets, and the welds inside."""
    r = Relief(LAYOUT)
    for side in ("left", "right"):
        low, high = side_way(2.44), side_way(3.99)
        for u in (-2.76, 0.0, 2.76):
            r.line(side, (u, low), (u, high), 0.010, 0.0022)
        for a, b in ((-5.24, -0.19), (0.19, 5.24)):
            for z in (1.02, 1.86):
                r.line(side, (a, z), (b, z), 0.009, 0.0014)
            r.line(side, ((a + b) / 2, 0.85), ((a + b) / 2, 2.24), 0.009, 0.0014)
        for z in (2.44, 3.67):
            r.line("in_" + side, (-5.7, in_way(z)), (5.7, in_way(z)), 0.02, 0.003)
    for end in ("front", "rear"):
        r.line(end, (0.0, end_way(2.46)), (0.0, end_way(3.98)), 0.010, 0.0020)
    for s in (-1, 1):  # the angle on the ridge
        r.line("saddle", (-5.0, s * 0.10), (5.0, s * 0.10), 0.02, 0.004)
    return r


import heaps  # noqa: E402 - needs the shape of the hopper
from heaps import load  # noqa: E402, F401
from inner import finish  # noqa: E402, F401
MODELS = {"hopper-wagon": ore, "hopper-wagon-empty": empty, "hopper-wagon-coal": coal}
VEHICLES = list(MODELS)
from colours import LIVERIES  # noqa: E402
