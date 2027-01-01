"""Containers and tank containers.

[2] ISO 668: lengths, widths and heights. ISO 1161: castings of 178 x 162 x 118 mm at the corners.
Corrugated sheets, rails, doors and everything on the tank are usual sizes of such containers, estimated after photos.
"""
import math
import numpy as np
from ends import CAST, U, rail
from shapes import *

P, W = "paint", 1.219  # [2] half of the width
ZINC, GASKET = (0.36, 0.37, 0.38, 0.7), (0.018, 0.018, 0.018)
cargo = "boxes"  # what the last model carries, for relief()

# The squares of the region "swatch"
FRAME, LONG, SHORT, TANK, WHITE, DARK, ACCENT = range(7)


def plain(m, shape, k, layout_size=4096):
    """Adds faces of `shape` in one plain colour, that of a square of "swatch"."""
    from wagon import LAYOUT
    uv = LAYOUT.place("swatch", [V(0, k + 0.5, 0.5)], None)
    m.faces += [(f[0], f[1], f[2], None, f[4], uv * len(f[0])) if f[2] == P else f for f in shape.faces]


def wave(a, b, pitch, flat, slope, depth):
    """A corrugated sheet from a to b: places and how far they lie back. It begins and ends at the front."""
    n = round((b - a) / pitch)
    k = (b - a) / n
    line = [(a, 0.0)]
    for i in range(n):
        o = a + i * k
        f, s = flat * k / 2, slope * k
        line += [(o + f, 0.0), (o + f + s, depth), (o + k - f - s, depth), (o + k - f, 0.0)]
    return line + [(b, 0.0)]


def sheet(m, line, face, z0, z1, isl):
    """Upright sheet; face(u, back, z) gives the points, u to the right as seen from outside."""
    for (a, p), (b, q) in zip(line, line[1:]):
        m.add([face(a, p, z0), face(b, q, z0), face(b, q, z1), face(a, p, z1)], P, isl=isl)


def casting(m, x, y, z, k, region, sy):
    """A corner casting between x and the inside; the holes are painted."""
    sx = 1 if x > 0 else -1
    a, b = (x, y, z), (x - sx * 0.162, y - sy * 0.178, z + 0.118)
    c = Mesh()
    c.box(a, b, P)
    side, end = ("cargo_left" if sx > 0 else "cargo_right"), region
    for f in c.faces:
        n = f[1][0]
        name = side if abs(n[0]) > 0.9 else end if end and n[1] * sy > 0.9 else "roof" if n[2] > 0.9 and z > 2 else None
        if name:
            m.faces.append((f[0], f[1], P, name, None, None))
        else:
            one = Mesh()
            one.faces = [f]
            plain(m, one, k)


def doors(m, y, s, z0, z1, region):
    """Two leaves with four locking bars, seen in the direction s (-1: at the front)."""
    # u to the right as seen from outside
    at = lambda u, back, z: V(-s * u, y - s * back, z)
    back = 0.035
    m.add([at(-1.10, back, z0 + 0.16), at(1.10, back, z0 + 0.16), at(1.10, back, z1 - 0.11), at(-1.10, back, z1 - 0.11)], P, isl=region)
    lo, hi = z0 + 0.16, z1 - 0.11

    def bar(a, b, r, tint=ZINC, n=5):
        m.cyl(a, b, r, U, n, caps=False, tint=tint)

    def block(u0, u1, v0, v1, b0, b1, tint=ZINC):
        m.box(at(u0, b0, v0), at(u1, b1, v1), U, tint=tint)
    for u in (-0.82, -0.34, 0.34, 0.82):
        bar(at(u, -0.005, z0 + 0.05), at(u, -0.005, z1 - 0.03), 0.017)
        for z in (z0 + 0.06, z1 - 0.10):  # cams and their keepers on the frame
            block(u - 0.05, u + 0.05, z, z + 0.05, -0.030, 0.004)
        for z in (lo + 0.10, lo + 0.62, lo + 1.45, hi - 0.14):  # bearings
            block(u - 0.045, u + 0.045, z, z + 0.07, -0.026, back)
        # The handle lies to the side and is held by a catch
        e = u + (0.40 if u in (-0.82, 0.34) else -0.40) * (1 if abs(u) > 0.5 else 1)
        h = lo + (0.82 if abs(u) > 0.5 else 0.98)
        block(min(u, e), max(u, e), h, h + 0.035, -0.032, -0.020)
        block(e - 0.03, e + 0.03, h - 0.04, h + 0.075, -0.020, back)
    for a in (-1, 1):  # hinges at the posts
        for z in np.linspace(lo + 0.16, hi - 0.28, 4):
            block(a * 1.13 - 0.07, a * 1.13 + 0.07, z, z + 0.12, -0.008, back, CAST)
    block(-0.012, 0.012, lo, hi, 0.018, back, GASKET)


def box(m, y0, y1, height, z0, front, rear):
    """
    A container from y0 to y1. `front` and `rear`: region of that end, or None if nobody sees it, and whether the doors are there.
    """
    z1, k = z0 + height, LONG if y1 - y0 > 8 else SHORT
    lo, hi = z0 + 0.155, z1 - 0.065
    for s, region in ((1, "cargo_left"), (-1, "cargo_right")):
        face = lambda u, back, z, s=s: V(s * (W - 0.012 - back), s * u, z)
        a, b = sorted((s * (y0 + 0.155), s * (y1 - 0.155)))
        sheet(m, wave(a, b, 0.278, 0.26, 0.245, 0.036), face, lo, hi, region)
        # Rails above and below, and the posts
        for r0, r1, out in ((z0 + 0.012, lo, 0.004), (hi, z1 - 0.006, 0.004)):
            p = [V(s * (W - out), s * a, r0), V(s * (W - out), s * b, r0), V(s * (W - out), s * b, r1), V(s * (W - out), s * a, r1)]
            m.add(p, P, isl=region)
            ledge = Mesh()
            z, up = (r1, 1) if r0 < 2 else (r0, -1)
            q = [V(s * (W - out), s * a, z), V(s * (W - out), s * b, z), V(s * (W - 0.06), s * b, z), V(s * (W - 0.06), s * a, z)]
            ledge.add(q if up > 0 else q[::-1], P)
            plain(m, ledge, k)
        for y, d, end in ((y0, 1, front[0]), (y1, -1, rear[0])):
            u = sorted((s * y, s * (y + d * 0.155)))
            p = [V(s * (W - 0.004), s * u[0], z0 + 0.118), V(s * (W - 0.004), s * u[1], z0 + 0.118), V(s * (W - 0.004), s * u[1], z1 - 0.118), V(s * (W - 0.004), s * u[0], z1 - 0.118)]
            m.add(p, P, isl=region)
            post = Mesh()
            post.add([V(s * (W - 0.004), y + d * 0.155, lo), V(s * (W - 0.06), y + d * 0.155, lo), V(s * (W - 0.06), y + d * 0.155, hi), V(s * (W - 0.004), y + d * 0.155, hi)][:: -s * d], P)
            plain(m, post, k)
            for z in (z0, z1 - 0.118):
                casting(m, s * W, y, z, k, end, -d)
    for y, s, (region, door) in ((y0, -1, front), (y1, 1, rear)):
        at = lambda u, back, z, y=y, s=s: V(-s * u, y - s * back, z)
        if region is None:
            shape = Mesh()
            shape.add([at(-W, 0.004, z0 + 0.1), at(W, 0.004, z0 + 0.1), at(W, 0.004, z1 - 0.01), at(-W, 0.004, z1 - 0.01)], P)
            plain(m, shape, k)
            continue
        for u0, u1, v0, v1 in ((-W + 0.004, -1.10, z0 + 0.118, z1 - 0.118), (1.10, W - 0.004, z0 + 0.118, z1 - 0.118), (-1.10, 1.10, z0 + 0.02, z0 + 0.16), (-1.10, 1.10, z1 - 0.11, z1 - 0.006)):
            m.add([at(u0, 0.004, v0), at(u1, 0.004, v0), at(u1, 0.004, v1), at(u0, 0.004, v1)], P, isl=region)
        # The reveal around the wall, which lies deeper
        shape = Mesh()
        c = [(-1.10, z0 + 0.16), (1.10, z0 + 0.16), (1.10, z1 - 0.11), (-1.10, z1 - 0.11)]
        for (a, b), (e, f) in zip(c, c[1:] + c[:1]):
            shape.add([at(a, 0.004, b), at(e, 0.004, f), at(e, 0.055, f), at(a, 0.055, b)], P)
        plain(m, shape, k)
        if door:
            doors(m, y, s, z0, z1, region)
        else:
            sheet(m, wave(-1.10, 1.10, 0.244, 0.45, 0.10, 0.045), lambda u, back, z: at(u, back + 0.006, z), z0 + 0.16, z1 - 0.11, region)
    m.add([V(-W + 0.01, y0 + 0.01, z1 - 0.008), V(W - 0.01, y0 + 0.01, z1 - 0.008), V(W - 0.01, y1 - 0.01, z1 - 0.008), V(-W + 0.01, y1 - 0.01, z1 - 0.008)], P, isl="roof")
    m.add([V(-W + 0.01, y0 + 0.01, z0 + 0.03), V(W - 0.01, y0 + 0.01, z0 + 0.03), V(W - 0.01, y1 - 0.01, z0 + 0.03), V(-W + 0.01, y1 - 0.01, z0 + 0.03)][::-1], U, tint=(0.02, 0.02, 0.02))


RADIUS, MIDDLE, BODY = 1.09, 1.32, 2.50  # of the tank: radius, its axis above the frame, half of the cylinder


def tank(m, yc, z0, front, rear):
    """A tank container of 20 feet: a frame with a clad tank for liquids."""
    z1, n, L = z0 + 2.591, 32, 3.029
    f = Mesh()
    for s in (-1, 1):
        for d in (-1, 1):
            x0, y0 = s * W, yc + d * L
            for z in (z0, z1 - 0.118):
                casting(m, x0, y0, z, FRAME + LONG, {-1: front, 1: rear}[d], d)
            f.box((x0 - s * 0.004, y0 - d * 0.004, z0 + 0.118), (x0 - s * 0.104, y0 - d * 0.104, z1 - 0.118), P, skip="-z+z")
            # Struts from the corners towards the tank
            f.cyl((s * 1.15, y0 - d * 0.08, z0 + 0.14), (s * 0.96, y0 - d * 1.15, z0 + 0.84), 0.035, P, 6, caps=False)
            f.prism([(s * 1.165, z0 + 0.95), (s * 1.165, z0 + 0.84), (s * 0.36, z0 + 0.10), (s * 0.24, z0 + 0.10)], P, (0, y0 - 0.05 * d + 0.02, 0), (1, 0, 0), (0, 0, 1), 0.04)
            f.prism([(s * 1.165, z1 - 0.95), (s * 1.165, z1 - 0.84), (s * 0.36, z1 - 0.08), (s * 0.24, z1 - 0.08)], P, (0, y0 - 0.05 * d + 0.02, 0), (1, 0, 0), (0, 0, 1), 0.04)
        f.box((s * W - s * 0.01, yc - L + 0.17, z0 + 0.03), (s * W - s * 0.09, yc + L - 0.17, z0 + 0.14), P)
        f.box((s * W - s * 0.01, yc - L + 0.10, z1 - 0.075), (s * W - s * 0.07, yc + L - 0.10, z1 - 0.01), P)
        # Saddles below the tank
        for y in (-1.9, 1.9):
            f.prism([(s * a, z0 + b) for a, b in ((0.25, 0.10), (1.13, 0.10), (1.07, 0.95), (0.90, 0.85), (0.55, 0.45), (0.25, 0.32))], P, (0, yc + y + 0.03, 0), (1, 0, 0), (0, 0, 1), 0.06)
    for d in (-1, 1):
        y0 = yc + d * L
        f.box((-W + 0.16, y0 - d * 0.004, z0 + 0.01), (W - 0.16, y0 - d * 0.094, z0 + 0.11), P, skip="-x+x")
        f.box((-W + 0.16, y0 - d * 0.004, z1 - 0.095), (W - 0.16, y0 - d * 0.094, z1 - 0.005), P, skip="-x+x")
    for y in (-1.9, 1.9):
        f.box((-W + 0.09, yc + y - 0.05, z0 + 0.04), (W - 0.09, yc + y + 0.05, z0 + 0.12), P)
    plain(m, f, LONG)
    # The tank with its bulging ends; each face goes to the region from which it is seen best
    profile = [(0, -2.90), (0.45, -2.875), (0.80, -2.79), (1.0, -2.67), (RADIUS, -BODY), (RADIUS, BODY), (1.0, 2.67), (0.80, 2.79), (0.45, 2.875), (0, 2.90)]
    t = Mesh()
    t.lathe(profile, P, (0, yc, z0 + MIDDLE), (0, 1, 0), n, 50)
    for p, no, *_ in t.faces:
        a = no.mean(0)
        if abs(p[:, 1].mean() - yc) > BODY:
            name = front if a[1] < 0 else rear
        elif a[2] > 0.75:
            name = "roof"
        else:
            name = "cargo_left" if a[0] > 0 else "cargo_right"
        m.faces.append((p, no, P, name, None, None))
    top = z0 + MIDDLE + RADIUS
    # Walkway, manhole and valves on top
    w = Mesh()
    for s in (-1, 1):
        w.box((s * 0.50, yc - L + 0.10, z1 - 0.045), (s * 0.92, yc + L - 0.10, z1 - 0.015), P)
        for y in (-2.2, -0.8, 0.8, 2.2):
            w.box((s * 0.70, yc + y - 0.02, z1 - 0.40), (s * 0.74, yc + y + 0.02, z1 - 0.04), P)
            w.box((s * 0.90, yc + y - 0.02, z1 - 0.045), (s * 1.18, yc + y + 0.02, z1 - 0.02), P)
    plain(m, w, DARK)
    m.lathe([(0.27, -0.10), (0.27, 0.05), (0.31, 0.055), (0.31, 0.085), (0.24, 0.115), (0, 0.125)], U, (0, yc, top), (0, 0, 1), 14, 50, tint=ZINC)
    for y in (0.75, 1.20):
        m.cyl((0, yc + y, top - 0.05), (0, yc + y, top + 0.09), 0.07, U, 8, tint=ZINC)
    # Ladder and the valve at the end, in a box
    y = yc + L - 0.03
    for x in (0.60, 0.92):
        m.cyl((x, y, z0 + 0.10), (x, y, z1 - 0.03), 0.014, U, 5, tint=ZINC)
    for z in np.arange(0.35, 2.4, 0.30):
        m.cyl((0.60, y, z0 + z), (0.92, y, z0 + z), 0.011, U, 5, caps=False, tint=ZINC)
    m.box((-0.22, y - 0.55, z0 + 0.14), (0.22, y - 0.07, z0 + 0.50), U, tint=ZINC)
    m.cyl((0, y - 0.08, z0 + 0.30), (0, y - 0.01, z0 + 0.30), 0.075, U, 10, tint=CAST)


def relief(r):
    if cargo == "boxes":
        # Ribs of the roof; plain plates at the corners
        for a, b in ((-9.161, 3.031), (3.103, 9.161)):
            def ribs(u, v, a=a, b=b):
                x = (u - a) / 0.209
                on = np.clip((0.99 - np.abs(v)) / 0.04, 0, 1) * np.clip((u - a - 0.35) / 0.03, 0, 1) * np.clip((b - 0.35 - u) / 0.03, 0, 1)
                return on * 0.018 * np.clip(np.abs((x % 1) - 0.5) * 6 - 1, 0, 1)
            r.field("roof", ribs)
        # The leaves of the doors are pressed: five fields, level
        z0, z1 = 1.155 + 0.16, 1.155 + 2.896 - 0.11
        h = (z1 - z0) / 5

        def leaf(u, v):
            on = np.clip((np.abs(u) - 0.09) / 0.03, 0, 1) * np.clip((1.02 - np.abs(u)) / 0.03, 0, 1) * (v > z0) * (v < z1)
            t = ((v - z0) / h) % 1
            return -0.022 * on * np.clip((0.5 - np.abs(t - 0.5)) * h / 0.03 - 1.6, 0, 1)
        r.field("end_front", leaf)
        r.line("end_front", (-1.10, z0), (1.10, z0), 0.012, -0.006)
        for u in (-1.10, 1.10):
            r.line("end_front", (u, z0), (u, z1), 0.012, -0.006)
    elif cargo == "tanks":
        # Bands that hold the cladding
        for c in (-6.132, 6.132):
            for u in (-2.45, -1.25, 0.0, 1.25, 2.45):
                for name, a, b in (("cargo_left", 1.16, 4.0), ("cargo_right", 1.16, 4.0), ("roof", -1.2, 1.2)):
                    r.line(name, (c + u, a), (c + u, b), 0.030, 0.006)
