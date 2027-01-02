"""Wagon for steel coils, type Shimmns, with five troughs and a sliding tarpaulin on hoops.

[1] Rail Cargo, data sheet "Shimmns B I 4668", 2024: 12.04 m over the buffers, pivots 7.00 m, 10.80 m between the end walls, 4.049 m high, 23.0 t empty,
    table of loads, places of the troughs (2.220 and 1.912 m apart). Its wagon has covers of steel sheet; the frame and the troughs are the same.
[2] Photos of wagons with tarpaulin (names with 4668, 4672, 4675 and 4677 in the list of references), one of them square to the side: hoops 1.07 m
    apart, shoulder at 3.2 m, lower edge, deep middle of the frame (lower edge at 0.49 m, 2.9 m long). Good to about 5 cm.
Everything else is an estimate after these photos.
"""
import math
import numpy as np
from shapes import *
import brakes
import cover
import ends
from cover import END, HALF, LOW
from ends import CAST, STEEL, U, YELLOW, rail
from textures import FRONT, LEFT, REAR, RIGHT, Layout, Relief

LENGTH, PIVOTS = 12.04, 7.00  # [1]
BEAM = LENGTH / 2 - ends.BUFFER_LENGTH  # 5.40, as [1] has 10.80 m
SILL, EDGE, DEEP = 1.25, 0.90, 0.49  # outer face of the side sill, its lower edge over the bogies and in the middle [2]
FLAT, RISE = 1.46, 2.35  # where the deep part ends and where its slope ends, from the middle [2]
DECK = 1.0
BOARD_Y, BOARD_Z, BOARD_X = (4.42, 5.28), (1.09, 2.49), 1.468  # the sheets at the ends of the cover [2]
GREY, SEAL, LINING = (0.058, 0.059, 0.062), (0.018, 0.018, 0.019), (0.12, 0.115, 0.11, 0.3)
COIL = (0.50, 0.51, 0.53, 1.0)
P = "paint"

LAYOUT = Layout(4096)
TALL = cover.ARC - LOW + 0.01
LAYOUT.add("left", 8, 8, 2 * END + 0.02, TALL, 340, -END - 0.01, cover.ARC, cover.skin(1))
LAYOUT.add("right", 8, 1372, 2 * END + 0.02, TALL, 340, -END - 0.01, cover.ARC, cover.skin(-1))
ROW = 2736
for i, (name, to) in enumerate((("front", FRONT), ("rear", REAR))):
    LAYOUT.add(name, 8 + 753 * i, ROW, 3.04, 3.40, 245, -1.52, 4.12, to)
for i, (name, to, u) in enumerate((("number_left", LEFT, -BOARD_Y[1]), ("number_right", RIGHT, -BOARD_Y[1]), ("signs_left", LEFT, BOARD_Y[0]), ("signs_right", RIGHT, BOARD_Y[0]))):
    LAYOUT.add(name, 1514 + 527 * i, ROW, 0.88, 1.42, 590, u - 0.01, BOARD_Z[1] + 0.01, to)
for i, (name, to) in enumerate((("web_left", LEFT), ("web_right", RIGHT))):
    LAYOUT.add(name, 8 + 2044 * i, 3584, 4.82, 0.56, 420, -2.41, 1.02, to)
for i, (name, to) in enumerate((("frame_left", LEFT), ("frame_right", RIGHT))):
    LAYOUT.add(name, 8, 3830 + 60 * i, 2 * BEAM + 0.04, 0.16, 300, -BEAM - 0.02, 1.03, to)


def flat(m, shape, origin, ex, ey, mat=P, isl=None, tint=None, uv=None):
    """One side of a level sheet; it is seen from where ex x ey points to."""
    o, ex, ey = V(*origin), V(*ex), V(*ey)
    pts, tris = triangulate(shape)
    for t in tris:
        m.add([o + ex * pts[i][0] + ey * pts[i][1] for i in t], mat, None, isl, tint)


# ---- Frame

def belly(y):
    """Lower edge of the side sill."""
    return EDGE + (DEEP - EDGE) * min(max((RISE - abs(y)) / (RISE - FLAT), 0), 1)


def sill(m, s):
    """The side sill, deep between the bogies, with the ledge that the cover runs on."""
    side = "left" if s > 0 else "right"
    at = [-BEAM, -2.4, -RISE, -FLAT, FLAT, RISE, 2.4, BEAM]
    for a, b in zip(at, at[1:]):
        name = f"web_{side}" if abs(a + b) < 4.8 else f"frame_{side}"
        for x, k, isl in ((SILL, 1, name), (SILL - 0.012, -1, name + "*")):
            p = [V(s * x, a, belly(a)), V(s * x, b, belly(b)), V(s * x, b, DECK - 0.012), V(s * x, a, DECK - 0.012)]
            m.add(p if k * s > 0 else p[::-1], P, isl=isl)
        # A flange along the lower edge
        line = [(1.17, 0), (1.285, 0), (1.285, 0.016), (1.17, 0.016)]
        for (x0, z0), (x1, z1) in zip(line, line[1:] + line[:1]):
            p = [V(s * x0, a, belly(a) + z0), V(s * x0, b, belly(b) + z0), V(s * x1, b, belly(b) + z1), V(s * x1, a, belly(a) + z1)]
            m.add(p if s > 0 else p[::-1], P, isl=name + "*")
    lo, hi = sorted((s * 1.17, s * 1.452))
    m.box((lo, -BEAM, DECK - 0.012), (hi, BEAM, DECK), P, isl=f"frame_{side}*")
    for y in (-FLAT, -0.50, 0.50, FLAT):
        m.box((s * SILL, y - 0.006, DEEP + 0.016), (s * 1.285, y + 0.006, DECK - 0.012), P, isl=f"web_{side}*", skip="+z-z")
    for d in (-1, 1):  # brackets below the ledge
        for y in (2.75, 3.50, 4.05, 4.85):
            m.prism([(SILL, EDGE + 0.016), (1.44, DECK - 0.012), (SILL, DECK - 0.012)][::1], P, (0, d * y + 0.006, 0), (s, 0, 0), (0, 0, 1), 0.012, isl=f"frame_{side}*")
        ends.tow_hook(m, s, d * 4.45, SILL + 0.02, 0.965)
        m.box((s * SILL, d * 4.45 - 0.09, 0.90), (s * (SILL + 0.03), d * 4.45 + 0.09, DECK - 0.012), P, isl=f"frame_{side}*")


def below(m):
    """Floor, cross beams, and the sill in the middle with the plates on the bogies."""
    m.box((-1.24, -BEAM, DECK - 0.02), (1.24, BEAM, DECK - 0.008), U, tint=GREY, skip="+z-x+x-y+y")
    for s in (-1, 1):
        for a, b in ((-BEAM, -2.0), (2.0, BEAM)):
            m.box((s * 0.18, a, 0.955), (s * 0.30, b, DECK - 0.02), U, tint=GREY, skip="+z")
        m.box((s * 0.24, -2.0, 0.93), (s * 0.30, 2.0, DECK - 0.02), U, tint=GREY, skip="+z")
        m.box((-1.05, s * PIVOTS / 2 - 0.28, 0.93), (1.05, s * PIVOTS / 2 + 0.28, DECK - 0.02), U, tint=GREY, skip="+z")
    for y in (-1.95, -1.46, -0.5, 0.5, 1.46, 1.95):
        m.box((-1.238, y - 0.035, 0.88), (1.238, y + 0.035, DECK - 0.02), U, tint=GREY, skip="+z-x+x")


def brake(m):
    """Between the deep sills, hung from the cross beams."""
    z = 0.68
    brakes.tank(m, (-0.62, -1.30, z), (-0.62, -0.10, z))
    brakes.tank(m, (0.66, 0.60, z), (0.66, 1.20, z), 0.14)
    brakes.cylinder(m, (0.02, -1.15, z))
    brakes.valve(m, (0.64, -0.15, z + 0.02))
    m.cyl((0.02, -0.2, z), (0.02, 1.75, z), 0.02, U, 6, tint=CAST)
    m.box((-0.30, 0.90, z - 0.012), (0.30, 0.97, z + 0.012), U, tint=CAST)
    brakes.pipe(m, LENGTH - 0.10, 0.40, 0.955)
    for x, ys, r in ((-0.62, (-1.10, -0.30), 0.17), (0.66, (0.72, 1.08), 0.14)):
        for y in ys:
            for k in (-1, 1):
                a, b = sorted((x + k * r, x + k * (r + 0.02)))
                m.box((a, y - 0.02, z), (b, y + 0.02, DECK - 0.02), U, tint=CAST)
    for x, y, top in ((0.02, -0.95, z + 0.16), (0.02, 1.70, z), (0.64, -0.15, z + 0.13)):
        m.box((x - 0.03, y - 0.025, top), (x + 0.03, y + 0.025, DECK - 0.02), U, tint=CAST)
    for s in (-1, 1):
        brakes.changeover(m, s, -s * 0.98, x=SILL + 0.022, z=0.76)
        brakes.handwheel(m, s, s * 1.90, x=1.375, z=0.79, r=0.19)


# ---- End walls

def wall(m):
    """The end at +Y. Its flat sheet stands at BEAM; posts, ribs and the gear that locks the cover are on the outside [2]."""
    y = BEAM
    line = cover.arch(0.035, 1.0)
    face = [(-x, z) for x, z in line]
    flat(m, face, (0, y, 0), (-1, 0, 0), (0, 0, 1), isl="rear")
    flat(m, line, (0, y - 0.012, 0), (1, 0, 0), (0, 0, 1), isl="rear*")
    # A rim round the edge that stands out, thick enough to keep the shape
    small = cover.arch(-0.025, 1.0)
    for a, b, k in ((line, line, 1), (small, small, -1)):
        for i in range(len(line) - 1):
            p = [V(a[i][0], y - 0.012, a[i][1]), V(a[i][0], y + 0.055, a[i][1]), V(a[i + 1][0], y + 0.055, a[i + 1][1]), V(a[i + 1][0], y - 0.012, a[i + 1][1])]
            m.add(p[::-1] if k > 0 else p, P, isl="rear*")
    for i in range(len(line) - 1):
        q = [V(c[0], y + 0.055, c[1]) for c in (line[i], line[i + 1], small[i + 1], small[i])]
        m.add(q[::-1], P, isl="rear")
    for s in (-1, 1):
        # The corner posts reach down beside the buffers
        top = [p for p in cover.arch(-0.027, 1.0)[:9] if p[0] > 1.13]
        post = [(1.13, 0.80), (1.41, 0.80)] + top[1:] + [(1.13, top[-1][1] + 0.05)]
        m.prism([(-s * x, z) for x, z in post], P, (0, y, 0), (-1, 0, 0), (0, 0, 1), 0.10, isl="rear")
        m.box((s * 1.13, y - 0.20, 0.80), (s * 1.41, y, DECK - 0.012), P, isl="rear*")
        # Posts beside the ladder, which get thinner above the beam
        a, b = sorted((s * 0.42, s * 0.50))
        m.prism([(y, 1.20), (y + 0.125, 1.24), (y + 0.125, 3.06), (y + 0.03, 3.88), (y, 3.90)], P, (a, 0, 0), (0, 1, 0), (0, 0, 1), b - a, isl="rear*")
        for z in (1.24, 1.64, 2.04, 2.44, 2.80):
            a, b = sorted((s * 0.50, s * 1.13))
            m.box((a, y, z), (b, y + 0.075, z + 0.045), P, isl="rear*", skip="-y-x+x")
    m.box((-1.13, y, 3.05), (1.13, y + 0.11, 3.13), P, isl="rear*", skip="-y-x+x")
    m.box((-0.42, y, 1.24), (0.42, y + 0.075, 1.30), P, isl="rear*", skip="-y-x+x")
    for z in (1.60, 1.90, 2.20, 2.50, 2.80):
        m.cyl((-0.42, y + 0.085, z), (0.42, y + 0.085, z), 0.015, U, 6, caps=False, tint=STEEL)
    # The shaft that turns the hooks at both corners, its lever and the rod down to it
    m.cyl((-1.38, y + 0.145, 3.20), (1.38, y + 0.145, 3.20), 0.022, U, 6, tint=STEEL)
    for x in (-0.95, -0.46, 0.46, 0.95):
        m.box((x - 0.025, y, 3.17), (x + 0.025, y + 0.17, 3.23), P, isl="rear*", skip="-y")
    m.cyl((0.62, y + 0.145, 1.62), (0.62, y + 0.145, 3.20), 0.016, U, 6, tint=STEEL)
    m.box((0.595, y + 0.07, 1.98), (0.645, y + 0.165, 2.03), U, tint=CAST)
    m.box((0.60, y + 0.13, 1.50), (0.64, y + 0.16, 1.66), U, tint=YELLOW)
    for s in (-1, 1):
        f = y + 0.10
        # Handrails on the corner posts: a long one and a loop for the foot of the ladder
        rail(m, [(s * 1.20, f, 1.52), (s * 1.20, f + 0.11, 1.52), (s * 1.20, f + 0.11, 2.50), (s * 1.20, f, 2.50)], 0.014, YELLOW, 0.06)
        rail(m, [(s * 1.20, f, 1.02), (s * 1.20, f + 0.09, 1.02), (s * 1.38, f + 0.09, 1.02), (s * 1.38, f + 0.09, 1.34), (s * 1.38, f, 1.34)], 0.012, YELLOW, 0.05)
        ends.lamp_bracket(m, s, f, 1.285, 1.44)
        # What holds the cover: a lug on the post with a hook that reaches round it
        for z in (2.12, 3.02):
            m.box((s * 1.34, f, z - 0.05), (s * 1.47, f + 0.03, z + 0.05), P, isl="rear*")
            m.box((s * 1.455, y + 0.02, z - 0.045), (s * 1.475, f + 0.03, z + 0.045), P, isl="rear*")
            m.cyl((s * 1.44, f + 0.015, z), (s * 1.50, f + 0.015, z), 0.024, U, 6, tint=STEEL)
            hook = [(f + 0.02, z - 0.015), (f + 0.02, z + 0.025), (f - 0.10, z + 0.035), (f - 0.20, z + 0.12), (f - 0.215, z + 0.10), (f - 0.19, z + 0.01), (f - 0.10, z - 0.035)]
            m.prism(hook, U, (s * 1.489 - 0.008, 0, 0), (0, 1, 0), (0, 0, 1), 0.016, tint=YELLOW)


def end(m):
    for s in (-1, 1):
        ends.buffer(m, s, LENGTH / 2)
        ends.hose(m, s, BEAM)
        ends.corner(m, s, BEAM)
    ends.coupling(m, BEAM)
    m.box((-0.20, BEAM, 0.90), (0.20, BEAM + 0.03, 1.20), U, tint=CAST, skip="-y")
    # The beam at the end
    m.box((-1.13, BEAM - 0.02, 0.88), (1.13, BEAM, 1.22), P, isl="rear*", skip="+y")
    flat(m, rect(-1.13, 0.88, 1.13, 1.22), (0, BEAM + 0.001, 0), (-1, 0, 0), (0, 0, 1), isl="rear")
    m.box((-1.24, BEAM - 0.20, 0.88), (1.24, BEAM - 0.02, 0.985), U, tint=GREY, skip="+y+z")
    wall(m)


OTHER = {"rear": "front", "left": "right", "right": "left"}


def both_ends(m):
    one = Mesh()
    end(one)
    m.extend(one)
    turned = Mesh().extend(one, TURN)
    turned.faces = [(*f[:3], f[3] and f[3].replace("rear", "front"), *f[4:]) for f in turned.faces]
    m.extend(turned)


# ---- What moves with the cover

def trim(m, place, k):
    """The steel hoop at an end of the cover with its seal, the sheets for the writing and the brackets for the hooks. k: -1 front, 1 rear."""
    y = place(k * END)
    lines = cover.arch(0.014, LOW), cover.arch(-0.03, LOW)
    a, b = sorted((y - k * 0.045, y + k * 0.060))
    for line, n in ((lines[0], 1), (lines[1], -1)):
        for p, q in zip(line, line[1:]):
            f = [V(p[0], a, p[1]), V(p[0], b, p[1]), V(q[0], b, q[1]), V(q[0], a, q[1])]
            m.add(f if n > 0 else f[::-1], U, tint=SEAL)
    for h, n in ((a, -1), (b, 1)):
        for i in range(len(lines[0]) - 1):
            f = [V(line[j][0], h, line[j][1]) for line, j in ((lines[0], i), (lines[0], i + 1), (lines[1], i + 1), (lines[1], i))]
            m.add(f if n < 0 else f[::-1], U, tint=SEAL)
    for s in (-1, 1):
        name = ("number" if s * k < 0 else "signs") + ("_left" if s > 0 else "_right")
        move = place(k * END) - k * END
        y0, y1 = sorted((k * BOARD_Y[0], k * BOARD_Y[1]))
        p = [V(s * BOARD_X, c, d) for c, d in ((y0, BOARD_Z[0]), (y1, BOARD_Z[0]), (y1, BOARD_Z[1]), (y0, BOARD_Z[1]))]
        p = p if s > 0 else p[::-1]
        m.add([q + V(0, move, 0) for q in p], P, uv=LAYOUT.place(name, p, None))
        m.box((s * (BOARD_X - 0.036), y0 + move, BOARD_Z[0]), (s * BOARD_X, y1 + move, BOARD_Z[1]), U, tint=(0.20, 0.20, 0.20), skip="+x" if s > 0 else "-x")
        e = k * (END - 0.03) + move
        for z in (2.12, 3.02):  # brackets that the hooks pull at
            m.box((s * 1.40, e - k * 0.25, z - 0.05), (s * 1.483, e, z + 0.05), U, tint=(0.33, 0.335, 0.34, 0.2), bevel=0.008)
            m.cyl((s * 1.47, e - k * 0.09, z), (s * 1.50, e - k * 0.09, z), 0.02, U, 6, tint=STEEL)
        # Handle to push the cover
        h = e - k * 0.10
        rail(m, [(s * 1.44, h, 2.60), (s * 1.50, h, 2.60), (s * 1.50, h, 2.90), (s * 1.44, h, 2.90)], 0.012, YELLOW, 0.03)


def runners(m, place):
    """The rail at the lower edge, rollers below the hoops and the studs that hold the cloth."""
    a, b = place(-END), place(END)
    for s in (-1, 1):
        lo, hi = sorted((s * 1.405, s * 1.449))
        m.box((lo, a, DECK), (hi, b, LOW + 0.012), U, tint=GREY)
        for k in range(cover.BAYS + 1):
            y = place(-END + cover.PITCH * k)
            y += 0.05 if k == 0 else -0.05 if k == cover.BAYS else 0
            m.cyl((s * 1.449, y, DECK + 0.026), (s * 1.470, y, DECK + 0.026), 0.026, U, 6, tint=STEEL)
            if 0 < k < cover.BAYS:
                ends.bolt(m, (s * 1.436, y, LOW + 0.05), (s, 0, 0), 0.016, 0.016, CAST)


# ---- Troughs and load

VALLEYS = (-4.132, -2.22, 0.0, 2.22, 4.132)  # [1]
SLOPE, FOOT = math.radians(28), 1.06
RIDGE = 0.13  # half the width of the flat top


def troughs(m):
    """Saddles across the wagon between the troughs, lined with plates; their heights are estimates from the drawing in [1]."""
    edges = [-BEAM + 0.02, *VALLEYS, BEAM - 0.02]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        if i == 0:
            p = [(a, DECK), (b, DECK), (b, FOOT), (a, FOOT + (b - a) * math.tan(SLOPE))]
        elif i == len(edges) - 2:
            p = [(a, DECK), (b, DECK), (b, FOOT + (b - a) * math.tan(SLOPE)), (a, FOOT)]
        else:
            c, h = (a + b) / 2, FOOT + ((b - a) / 2 - RIDGE) * math.tan(SLOPE)
            p = [(a, DECK), (b, DECK), (b, FOOT), (c + RIDGE, h), (c - RIDGE, h), (a, FOOT)]
        m.prism(p, U, (-1.20, 0, 0), (0, 1, 0), (0, 0, 1), 2.40, tint=GREY)
        # Lining of the slopes
        for (y0, z0), (y1, z1) in zip(p, p[1:] + p[:1]):
            d = np.array([y1 - y0, z1 - z0])
            if y0 > y1 and abs(d[1]) > 0.2:
                n = unit(np.array([d[1], -d[0]]))
                n *= np.sign(n[1])
                q0, q1 = np.array([y0, z0]) + d * 0.06, np.array([y0, z0]) + d * 0.94
                for x0, x1 in ((-1.12, -0.06), (0.06, 1.12)):
                    low = [V(x, *q) for x, q in ((x0, q0), (x1, q0), (x1, q1), (x0, q1))]
                    up = [c + V(0, *n) * 0.018 for c in low]
                    for f in (up, *([low[j], low[(j + 1) % 4], up[(j + 1) % 4], up[j]] for j in range(4))):
                        f = np.array(f)
                        out = f.mean(0) - (sum(low) / 4 - V(0, *n) * 0.02)
                        m.add(f if newell(f) @ out > 0 else f[::-1], U, tint=LINING)
    for s in (-1, 1):  # the deck beside the saddles
        m.box((s * 1.17, -BEAM, DECK - 0.002), (s * 1.44, BEAM, DECK + 0.004), U, tint=GREY)


def coil(m, y, r, wide, x=0.0):
    """A coil of steel sheet across the wagon, held by its trough, with straps and the arms that keep it from moving sideways."""
    z, bore = FOOT + 0.018 / math.cos(SLOPE) + r / math.cos(SLOPE), 0.305
    shade = lambda k: tuple(c * k for c in COIL[:3]) + (1.0,)
    h = wide / 2
    o, ax = (x - h, y, z), (1, 0, 0)
    m.lathe([(r, 0), (r, wide)], U, o, ax, 32, tint=COIL)
    m.lathe([(bore, wide), (bore, 0)], U, o, ax, 18, 40, tint=shade(0.35))
    # The edges of the sheet: turns that stand out by a few millimetres
    rings = np.linspace(bore, r, 5)
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        t, d = shade((0.62, 0.80)[i % 2]), (0.0, 0.006)[i % 2]
        m.lathe([(b, wide - d), (a, wide - d)], U, o, ax, 32, tint=t)
        m.lathe([(a, d), (b, d)], U, o, ax, 32, tint=t)
    for a in (-0.30, 0.30):
        m.lathe([(r + 0.003, h + a * wide - 0.016), (r + 0.003, h + a * wide + 0.016)], U, o, ax, 32, tint=(0.06, 0.06, 0.065, 0.4))
    for s in (-1, 1):
        for k in (-1, 1):
            b = y + k * (r * math.sin(SLOPE) + 0.22)
            foot = FOOT + abs(b - y) * math.tan(SLOPE)
            a = s * (h + 0.075) + x
            m.box((a - 0.04, b - 0.05, foot - 0.02), (a + 0.04, b + 0.05, foot + 0.62), U, tint=(0.11, 0.045, 0.030), skip="-z")
            m.box((a - s * 0.06 - 0.02, b - 0.06, foot + 0.18), (a - s * 0.06 + 0.02, b + 0.06, foot + 0.58), U, tint=SEAL, skip="-z")


def frame(m):
    both_ends(m)
    for s in (-1, 1):
        sill(m, s)
    below(m)
    brake(m)


def closed(m):
    frame(m)
    stay = lambda y: y
    cover.closed(m, LAYOUT)
    runners(m, stay)
    for k in (-1, 1):
        trim(m, stay, k)


def opened(m):
    frame(m)
    troughs(m)
    for y, r, w in ((-2.22, 0.87, 1.25), (0.0, 0.94, 1.30), (2.22, 0.87, 1.25)):
        coil(m, y, r, w)
    cover.bundle(m, LAYOUT)
    runners(m, cover.pushed)
    for k in (-1, 1):
        trim(m, cover.pushed, k)


def relief():
    r = Relief(LAYOUT)
    cover.relief(r)
    for e in ("front", "rear"):  # welds of the sheets above the beam, and a shallow press line
        for x in (-0.46, 0.46):
            r.line(e, (x - 0.06, 3.13), (x - 0.06, 3.95), 0.008, 0.002)
        r.line(e, (-1.1, 2.24), (1.1, 2.24), 0.010, 0.002)
    for b in ("number_left", "number_right", "signs_left", "signs_right"):
        u = -BOARD_Y[1] if b.startswith("number") else BOARD_Y[0]
        for x in (0.05, 0.43, 0.81):
            for z in (BOARD_Z[0] + 0.05, BOARD_Z[1] - 0.05):  # rivets
                r.field(b, lambda a, c, x=x + u, z=z: 0.004 * np.clip(1.5 - np.hypot(a - x, c - z) / 0.010, 0, 1))
    return r


def rough(image, names=("left", "right")):
    """The cloth is less shiny than paint. `image`: roughness of the whole texture, rows from the bottom."""
    k = image.shape[0] / LAYOUT.size
    for name in names:
        r = LAYOUT.regions[name]
        a = image[::-1][round(r.y * k):round((r.y + r.h) * k), round(r.x * k):round((r.x + r.w) * k)]
        a += 0.17
    return image


MODELS = {"coil-wagon": closed, "coil-wagon-open": opened}
VEHICLES = ["coil-wagon", "coil-wagon-empty", "coil-wagon-open"]
from schemes import LIVERIES  # noqa: E402  needs the layout above
