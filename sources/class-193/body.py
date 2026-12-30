"""The body: front, sides, roof of the cabs, and the empty cabs behind the glass."""
import math
import numpy as np
from measures import *
from shapes import *

# ---- The surface of the lower front. q runs from the middle along the front, around the corner and on along the side.

_dy0 = 0.09  # how far the front is set back at the corner
_b = [V(MASK, 0), V(MASK + 0.17, 0.17 * 0.164), V(SIDE, 0.17), V(SIDE, 0.36)]
_t = np.linspace(0, 1, 200)
_c = ((1 - _t) ** 3)[:, None] * _b[0] + (3 * _t * (1 - _t) ** 2)[:, None] * _b[1] + (3 * _t**2 * (1 - _t))[:, None] * _b[2] + (_t**3)[:, None] * _b[3]
_l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_c, axis=0), axis=1))])
QE = MASK + _l[-1]


def y0(z):
    d = CREASE - z
    return NOSE_Y + LEAN * d + 0.012 * d * (d - 0.95)


def lower(q, z):
    a = abs(q)
    if a <= MASK:
        x, y = a, _dy0 * (a / MASK) ** 2
    elif a <= QE:
        x, y = np.interp(a - MASK, _l, _c[:, 0]), _dy0 + np.interp(a - MASK, _l, _c[:, 1])
    else:
        x, y = SIDE, _dy0 + 0.36 + a - QE
    return V(math.copysign(x, q) if q else 0.0, y0(z) + y, z)


# The bent line between side and front, [2]: y, z
_crease = [(-9.02, 2.33), (-8.967, 2.35), (-8.86, 2.405), (-8.752, 2.49), (-8.58, 2.725), (-8.43, 2.96), (-8.275, 3.157), (-8.12, 3.275), (SEAM, SHOULDER)]
_cs = spline(_crease)
_ct = np.array([_cs(t) for t in np.linspace(0, 1, 300)])


def crease_z(y):
    return float(np.interp(y, _ct[:, 0], _ct[:, 1]))


def corner_top(q):
    z = CREASE
    for _ in range(30):
        z = crease_z(lower(q, z)[1])
    return z


CORNER = np.linspace(MASK, QE, 13)
CORNER_TOP = [corner_top(q) for q in CORNER]
LINE_Z = list(np.linspace(NOSE_BOTTOM, CORNER_TOP[-1], 9)[1:-1])
_e = lower(QE, CORNER_TOP[-1])
SIDE_LINE = [tuple(p) for p in _ct if p[0] > _e[1] + 0.03][::9]  # from the corner back to the seam
if SEAM - SIDE_LINE[-1][0] > 0.01:
    SIDE_LINE.append((SEAM, SHOULDER))

# ---- The surface of the upper front with the windscreens. s runs up from the bend, x to the side.

# [2] y, z at the middle, from the bend to the roof
_mid = spline([(NOSE_Y, CREASE), (-9.043, 2.53), (-8.92, 2.88), (-8.767, 3.196), (-8.598, 3.49), (-8.43, 3.667), (-8.18, 3.824), (SEAM, ROOF_TOP)])
_mt = np.linspace(0, 1, 300)
_mp = np.array([_mid(t) for t in _mt])
_ml = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_mp, axis=0), axis=1))])
S_END = _ml[-1]


def upper(x, s):
    t = np.interp(s, _ml, _mt)
    y, z = _mid(t)
    k = s / S_END
    dy = np.interp(k, [0, 0.12, 0.62, 1], [_dy0, _dy0, 0.12, 0.0])
    dz = np.interp(k, [0, 0.12, 0.62, 1], [0, 0, -0.03, -0.08])
    w = (x / MASK) ** 2
    return V(x, y + dy * w, z + dz * w)


def s_of(z):
    return float(np.interp(z, _mp[:, 1], _ml))


def offset(f, d):
    """The same surface, d further out."""
    e = 1e-4

    def g(a, b):
        n = np.cross(f(a + e, b) - f(a - e, b), f(a, b + e) - f(a, b - e))
        return f(a, b) + unit(n) * d

    return g


def cheek():
    """The strip between the front and the bent line, as a net [along][across], and its last cross-section."""
    line = [lower(q, z) for q, z in zip(CORNER, CORNER_TOP)] + [V(SIDE, y, z) for y, z in SIDE_LINE]
    line = np.array(line)
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    P, N = [], []
    m = 8
    for i, c in enumerate(line):
        k = ln[i] / ln[-1]
        s = S_END * k
        b = upper(MASK, s)
        tb = unit(upper(MASK, s) - upper(MASK - 1e-3, s))
        tc = unit(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)])
        down = unit(np.cross(tc, V(1, 0, 0)))  # in the side, away from the strip
        if down[2] > 0:
            down = -down
        out = unit(down + 0.28 * V(1, 0, 0))
        if i == len(line) - 1:
            # The last cross-section is flat, because the roof goes on from it.
            tb, out = unit(tb * V(1, 0, 1)), unit(out * V(1, 0, 1))
        h = np.linalg.norm(c - b)
        u = np.linspace(0, 1, m + 1)[:, None]
        P.append((2 * u**3 - 3 * u**2 + 1) * b + (u**3 - 2 * u**2 + u) * h * 0.70 * tb + (-2 * u**3 + 3 * u**2) * c + (u**3 - u**2) * h * 0.85 * out)
    return np.array(P)


CHEEK = cheek()
SECTION = CHEEK[-1]  # from the roof down to the side, at the seam

# ---- What is cut into the front

S_BAND = s_of(2.50), s_of(3.525)


def split(z):
    """Where the front ends and the corner begins, for the texture and the lamps."""
    return MASK - (CREASE - z) * 0.121


def panel_edge(z):
    return split(z) - 0.016


def vee(z):
    return 0.168 + (z - 1.39) * 0.235  # [3]


# [3] The slots: z of the upper and the lower edge, each at the outside and at the inside
SLOTS = [((1.978, 1.917), (1.949, 1.885)), ((1.823, 1.786), (1.780, 1.743)), ((1.669, 1.652), (1.627, 1.607)), ((1.516, 1.515), (1.476, 1.476))]


def both(m, build):
    """What `build` makes for the side x > 0, and the same mirrored."""
    a = Mesh()
    build(a)
    m.extend(a)
    m.extend(a, MIRROR_X)


def front(m):
    """The front with x to both sides."""
    top, gap = 2.272, 0.012
    # The band around the flap
    line = [(q, CREASE) for q in np.linspace(-MASK, MASK, 23)] + [(split(NOSE_BOTTOM), NOSE_BOTTOM), (panel_edge(NOSE_BOTTOM), NOSE_BOTTOM), (panel_edge(top), top)]
    line += [(-panel_edge(top), top), (-panel_edge(NOSE_BOTTOM), NOSE_BOTTOM), (-split(NOSE_BOTTOM), NOSE_BOTTOM)]
    m.surface(lower, line, "paint", step=(0.11, 0.3), isl="front")
    # The flap: middle part ...
    pe = lambda z: panel_edge(z) - gap
    t, b = top - gap, NOSE_BOTTOM + 0.004
    half = [(vee(b), b), (vee(1.80), 1.80)] + rounded([(vee(1.80), 1.80), (vee(1.93), 1.917), (pe(1.978), 1.978)], [0, 0.05, 0], 4)[1:-1] + [(pe(1.978), 1.978), (pe(t), t)]
    line = half + [(-x, z) for x, z in half[::-1]]
    line = rounded(line, [0.02 if abs(p[1] - t) < 1e-6 else 0 for p in line], 3)
    holes = [circle(s * x, 2.225, 0.013, 8) for s in (-1, 1) for x in (0.35, 1.035)]
    m.surface(lower, line, "paint", holes=holes, step=(0.11, 0.2), isl="front")
    m.rim(lower, line, "paint", 0.03, isl="front_edge")
    # ... and the blades between the slots
    deep = offset(lower, -0.012)
    for sg in (-1, 1):
        for i in range(4):
            zo, zi = SLOTS[i][1]
            uo, ui = SLOTS[i + 1][0] if i < 3 else (b, b)
            q = [(sg * (vee(ui) + 0.003), ui), (sg * pe(uo), uo), (sg * pe(zo), zo), (sg * (vee(zi) + 0.003), zi)]
            m.surface(deep, q, "paint", step=(0.13, 0.3), isl="front")
            m.rim(deep, q, "paint", 0.03, isl="front_edge")
    # Behind it perforated steel
    back = offset(lower, -0.034)
    n = len(m.faces)
    m.surface(back, [(-panel_edge(NOSE_BOTTOM) - 0.01, NOSE_BOTTOM), (panel_edge(NOSE_BOTTOM) + 0.01, NOSE_BOTTOM), (panel_edge(top) + 0.01, top + 0.01), (-panel_edge(top) - 0.01, top + 0.01)], "grille", step=(0.2, 0.5))
    m.faces[n:] = [(p, w, a, None, None, [(c[0] * 20, c[2] * 20) for c in p]) for p, w, a, *_ in m.faces[n:]]
    # The floor of the nose
    line = [lower(q, NOSE_BOTTOM) for q in np.linspace(-QE, QE, 25)]
    m.add([V(SIDE, SEAM, NOSE_BOTTOM), *line[::-1], V(-SIDE, SEAM, NOSE_BOTTOM)], "underframe", tint=GREY)
    both(m, corner)
    screens(m)


GREY, DARK, BLACK, SILVER = (0.075, 0.077, 0.080), (0.035, 0.036, 0.038), (0.012, 0.012, 0.013), (0.42, 0.43, 0.45)


PANEL, WHITE = (0.46, 0.47, 0.46), (0.62, 0.62, 0.60)
LAMPS = (1.862, 1.652)  # [3] heights of the upper and the lower lamp


def eight(x, z1, z0, r, neck=0.062, n=12):
    """Two circles above each other that flow together, [3]."""
    top = z1 + r * np.sin(np.linspace(math.pi / 2, 0, n))
    z = np.concatenate([top, np.linspace(z1, z0, n)[1:-1], z0 - r * np.sin(np.linspace(0, math.pi / 2, n))])
    w = [np.sqrt(np.maximum(r * r - (z - c) ** 2, 0)) for c in (z1, z0)] + [np.where((z < z1) & (z > z0), neck, 0.0)]
    w = sum(q ** 7 for q in w) ** (1 / 7)
    return [(x - a, b) for a, b in zip(w, z)] + [(x + a, b) for a, b in list(zip(w, z))[-2:0:-1]]


def diodes(m, c, r, inside="light_tail"):
    """White disc with rings of small diodes. In its dark middle is the tail light (an estimate), or nothing. c: middle of its rear."""
    ax, h = V(0, -1, 0), 0.028
    m.lathe([(r, 0), (r, h), (0.034, h), (0.034, h - 0.014)], "underframe", c, ax, 28, 30, tint=WHITE)
    m.lathe([(0.034, h - 0.014), (0.022, h - 0.007), (0.0, h - 0.004)], inside, c, ax, 14, 60)
    for k in np.arange(0.043, r - 0.005, 0.0105):
        n = round(2 * math.pi * k / 0.0125)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (round(k / 0.0105) % 2)) / n
            p = c + V(k * math.cos(a), -h, k * math.sin(a))
            foot = [p + 0.0045 * V(math.cos(b), 0, math.sin(b)) for b in np.arange(4) * math.pi / 2]
            for q in range(4):
                m.add([foot[q], foot[(q + 1) % 4], p + V(0, -0.004, 0)], "light_head")


def seven_lenses(m, c, r):
    """The lamp for the full beam: seven lenses in a dark disc with a ring of chrome, [3]."""
    ax, h = V(0, -1, 0), 0.016
    m.lathe([(r + 0.006, 0), (r + 0.006, h + 0.008), (r, h + 0.008), (r - 0.002, h)], "metal", c, ax, 28, 30)
    m.lathe([(r - 0.002, h), (0, h)], "underframe", c, ax, 28, 30, tint=(0.10, 0.10, 0.10))
    for i in range(7):
        a = i * math.pi / 3
        o = c + (V(0, -h, 0) if i == 6 else V(0.051 * math.cos(a), -h, 0.051 * math.sin(a)))
        m.lathe([(0.0235, 0), (0.0225, 0.012), (0.020, 0.012), (0.009, 0.003)], "metal", o, ax, 14, 40)
        m.lathe([(0.009, 0.003), (0.007, 0.008), (0, 0.010)], "light_head", o, ax, 8, 80)


def corner(m):
    """The corner with its lamps, x > 0."""
    hl = [(split(1.483) + 0.013, 1.483), (QE - 0.15, 1.515), (QE - 0.125, 2.085), (split(1.985) + 0.013, 1.985)]
    hl = rounded(hl, [0.02, 0.085, 0.03, 0.02], 5)
    line = [(split(NOSE_BOTTOM), NOSE_BOTTOM), (QE, NOSE_BOTTOM)] + [(QE, z) for z in LINE_Z] + list(zip(CORNER, CORNER_TOP))[::-1]
    m.surface(lower, line, "paint", holes=[hl], step=(0.045, 0.2), isl="side")
    # The black edge of the glass, the glass, and the bowl behind it
    glass = inset(hl, 0.026)
    m.surface(lower, hl, "rubber", holes=[glass], step=(0.045, 0.2))
    m.surface(lower, glass, "lamp_glass", step=(0.05, 0.2))
    m.rim(lower, glass, "rubber", 0.035)
    # Everything in it looks straight ahead, so it is made as a plate in a plane that leans like the front
    bowl = offset(lower, -0.035)
    qm = float(np.interp(1.195, _c[:, 0], _l)) + MASK
    hollow8 = eight(qm, *LAMPS, 0.108)
    m.surface(bowl, glass, "underframe", holes=[hollow8], step=(0.045, 0.1), tint=PANEL)
    # The hollow goes straight back from the line on the curved panel to a flat bottom
    ring = np.array([bowl(*q) for q in hollow8])
    back = ring[:, 1].max() + 0.03
    foot = ring.copy()
    foot[:, 1] = back
    m.grid(np.array([ring, foot]), "underframe", closed_v=True, tint=PANEL, flip=True)
    pts, tris = triangulate([(p[0], p[2]) for p in foot])
    for t in tris:
        m.add([V(pts[a][0], back, pts[a][1]) for a in t], "underframe", tint=PANEL)
    seven_lenses(m, V(bowl(qm, LAMPS[0])[0], back, LAMPS[0]), 0.080)
    diodes(m, V(bowl(qm, LAMPS[1])[0], back, LAMPS[1]), 0.090)
    # The handrail beside it
    n = lambda q, z, d: offset(lower, d)(q, z)
    a, b, q = 2.30, 1.47, QE - 0.035
    m.tube([n(q, a, 0.0), n(q, a, 0.045), n(q, a - 0.012, 0.06), n(q, b + 0.1, 0.06), n(q - 0.01, b + 0.02, 0.05), n(q - 0.02, b, 0.0)], 0.0125, "rubber", 8, caps=False)


PANE = 0.042, 1.036


def panes():
    """The outlines of the two windscreens on the upper front."""
    a, b = S_BAND[0] + 0.045, S_BAND[1] - 0.045
    r = [(PANE[0], a), (PANE[1], a), (PANE[1] - 0.012, b), (PANE[0], b)]
    return [rounded(r, 0.03, 3), rounded([(-x, s) for x, s in r[::-1]], 0.03, 3)]


LAMP_BOX = (0.272, s_of(3.54), s_of(3.80))


def screens(m):
    a, b = S_BAND
    frame = rounded([(-MASK + 0.012, a), (MASK - 0.012, a), (MASK - 0.022, b), (-MASK + 0.022, b)], 0.03, 3)
    w, l0, l1 = LAMP_BOX
    lamp = rounded([(-w, l0), (w, l0), (w - 0.004, l1), (-w + 0.004, l1)], 0.012, 2)
    sides = [S_END * _k(i) for i in range(len(CHEEK))]
    line = [(x, 0) for x in np.linspace(-MASK, MASK, 23)] + [(MASK, s) for s in sides[1:-1]] + [(x, S_END) for x in np.linspace(MASK, -MASK, 23)] + [(-MASK, s) for s in sides[-2:0:-1]]
    m.surface(upper, line, "paint", holes=[frame, lamp], step=(0.11, 0.11), isl="front")
    p = panes()
    m.surface(upper, frame, "rubber", holes=p, step=(0.2, 0.15))
    for q in p:
        m.surface(offset(upper, -0.004), q, "glass", step=(0.2, 0.16))
        m.rim(upper, q, "rubber", 0.05)
    # The third headlamp stands upright in a box behind glass in the slope
    glass = inset(lamp, 0.014)
    m.surface(upper, lamp, "rubber", holes=[glass], step=(0.2, 0.2))
    m.surface(offset(upper, -0.002), glass, "lamp_glass", step=(0.2, 0.2))
    L = [upper(*q) for q in ccw(glass)]
    back, z0, z1 = max(p[1] for p in L) + 0.012, min(p[2] for p in L), max(p[2] for p in L)
    foot = [V(p[0], back, p[2]) for p in L]
    middle = V(0, back, (z0 + z1) / 2)
    for i in range(len(L)):
        j = (i + 1) % len(L)
        w4 = np.array([L[i], L[j], foot[j], foot[i]])
        if newell(w4) @ (middle - w4.mean(0)) < 0:
            w4 = w4[::-1]
        m.add(w4, "underframe", tint=PANEL)
        m.add(w4[::-1], "interior")
    foot = foot if newell(np.array(foot))[1] < 0 else foot[::-1]
    m.add(foot, "underframe", tint=PANEL)
    m.add(foot[::-1], "interior")
    diodes(m, middle, 0.086, "glass")
    # Edge at the rear, down to the roof behind it
    n = len(sides)


def _k(i):
    line = np.array([CHEEK[j][-1] for j in range(len(CHEEK))])
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    return ln[i] / ln[-1]


def side(m):
    """A quarter of the sides: x > 0, y < 0, from the corner to the middle of the vehicle."""
    f = lambda y, z: V(SIDE, y, z)
    g = 0.007  # half the gap at the seam
    a = lower(QE, NOSE_BOTTOM)
    # The end of the front
    line = [(a[1], NOSE_BOTTOM), (SEAM - g, NOSE_BOTTOM), (SEAM - g, SHOULDER)] + [p for p in SIDE_LINE[::-1] if p[0] < SEAM - g - 0.01] + [(_e[1], _e[2])] + [(lower(QE, z)[1], z) for z in LINE_Z[::-1]]
    m.surface(f, line, "paint", holes=[circle(-8.49, 1.89, 0.05, 14)], isl="side", step=(9, 9))
    m.lathe([(0.05, -0.02), (0.05, 0.004), (0.036, 0.004), (0.03, -0.012), (0.0, -0.012)], "rubber", (SIDE, -8.49, 1.89), (1, 0, 0), 14)
    # The rest in one piece
    door, slot = rect(*DOOR, 0.07, 5), rect(-6.875, 1.15, -6.527, 1.335, 0.035, 4)
    lift = [rounded([(y - 0.143, 1.205), (y + 0.143, 1.205), (y + 0.143, 1.352), (y - 0.143, 1.352)], 0.072, 5) for y in (-7.433, -2.033)]
    line = [(SEAM + g, 0.80), (-7.44, 0.80), (-6.92, BOTTOM), (0, BOTTOM), (0, WALL_TOP), (CAB_END, WALL_TOP), (CAB_END, SHOULDER), (SEAM + g, SHOULDER)]
    line = rounded(line, [0, 0.35, 0.35, 0, 0, 0, 0, 0], 5)
    m.surface(f, line, "paint", holes=[door, slot, *lift], isl="side", step=(9, 9))
    # The seam
    m.add([V(SIDE - 0.006, SEAM - g, 0.80), V(SIDE - 0.006, SEAM + g, 0.80), V(SIDE - 0.006, SEAM + g, SHOULDER), V(SIDE - 0.006, SEAM - g, SHOULDER)], "rubber")
    # The step in the frame and the holes for lifting
    m.rim(f, slot, "underframe", 0.16, tint=DARK)
    m.prism(slot, "underframe", (SIDE - 0.17, 0, 0), (0, 1, 0), (0, 0, 1), 0.01, tint=BLACK, back=False)
    m.box((SIDE - 0.15, -6.87, 1.15), (SIDE + 0.012, -6.532, 1.165), "metal")
    for h in lift:
        m.rim(f, h, "underframe", 0.10, tint=GREY)
        m.prism(h, "underframe", (SIDE - 0.11, 0, 0), (0, 1, 0), (0, 0, 1), 0.01, tint=DARK, back=False)
        c = np.mean(h, 0)
        m.lathe([(0.055, 0), (0.055, 0.07), (0.045, 0.08), (0.0, 0.08)], "underframe", (SIDE - 0.10, c[0], c[1]), (1, 0, 0), 14, tint=GREY)
    doors(m)


def doors(m):
    f = lambda y, z: V(SIDE, y, z)
    y, z, y2, z2 = DOOR
    out, leaf = rect(*DOOR, 0.07, 5), rect(y + 0.012, z + 0.012, y2 - 0.012, z2 - 0.012, 0.06, 5)
    m.rim(f, out, "rubber", 0.03)
    m.surface(lambda a, b: V(SIDE - 0.012, a, b), out, "rubber", holes=[leaf], step=(9, 9))
    win = rect(*DOOR_WINDOW, 0.07, 5)
    d = lambda a, b: V(SIDE - 0.006, a, b)
    m.surface(d, leaf, "paint", holes=[win], isl="side", step=(9, 9))
    m.rim(d, leaf, "rubber", 0.01, inward=False)
    # The window with its seal, which stands out a little
    pane = inset(win, 0.032)
    seal = inset(win, 0.016)
    e = lambda h: (lambda a, b: V(SIDE - 0.006 + h, a, b))
    n = len(win)
    A, B, C = [np.array([e(h)(*q) for q in l]) for h, l in ((0.0, ccw(win)), (0.012, seal), (0.0, pane))]
    m.grid(np.array([A, B, C]), "rubber", closed_v=True, flip=True)
    m.surface(e(-0.002), pane, "glass", step=(9, 9))
    m.rim(d, pane, "rubber", 0.04)
    # Sill, handle and rails
    m.box((SIDE - 0.01, y + 0.09, z - 0.045), (SIDE + 0.022, y2 - 0.09, z - 0.022), "metal", 0.004)
    h = y + 0.055
    m.box((SIDE - 0.01, h - 0.02, 1.70), (SIDE + 0.006, h + 0.02, 1.90), "metal", 0.005)
    m.tube([(SIDE, h, 1.86), (SIDE + 0.045, h, 1.86), (SIDE + 0.05, h + 0.02, 1.86), (SIDE + 0.05, h + 0.13, 1.85)], 0.0105, "metal", 8)
    x = RAIL_OUT - 0.017
    for r in (-7.083, -6.325):
        path = [(SIDE + 0.008, r, 2.93), (SIDE + 0.008, r, 2.86), (x, r, 2.79), (x, r, 1.33), (SIDE + 0.008, r, 1.26), (SIDE + 0.008, r, 1.16)]
        m.tube(path, [0.013, 0.013, 0.017, 0.017, 0.013, 0.013], "metal", 10)
        for zz in (2.90, 1.19):
            m.box((SIDE, r - 0.02, zz - 0.045), (SIDE + 0.02, r + 0.02, zz + 0.045), "metal", 0.005)
    # The camera that has taken the place of a mirror
    m.lathe([(0.0, 0.012), (0.075, 0.012), (0.085, 0.006), (0.085, 0.0)][::-1], "underframe", (SIDE, -6.085, 3.05), (1, 0, 0), 18, tint=SILVER)
    m.prism(rounded([(-0.062, -0.03), (0.055, -0.03), (0.055, 0.035), (-0.062, 0.035)], 0.012, 3), "underframe", (SIDE + 0.008, -6.085, 3.05), (0, 1, 0), (0, 0, 1), 0.055, 0.01, tint=SILVER, back=False)
    m.box((SIDE + 0.02, -6.152, 3.027), (SIDE + 0.056, -6.146, 3.075), "rubber")


# ---- The roof of the cab

FLOOR = 3.70  # of the hollow between the shoulders, [3]
RIDGE = 0.90


def hollow(y):
    """Height of the hollow. It begins level with the front and gets deeper towards the machine room, [3]."""
    return float(np.interp(-abs(y), [SEAM, -7.3, CAB_END], [ROOF_TOP - 0.03, 3.765, FLOOR]))


def cab_roof(m):
    """x > 0. The cross-section at the seam goes on to the machine room; in the middle the roof lies lower, for the pantograph."""
    g = 0.007
    ys = [SEAM + g, CAB_END]
    m.grid(np.array([[V(p[0], y, p[2]) for p in SECTION] for y in ys]), "paint", isl="side", flip=True)
    m.grid(np.array([[V(p[0] - (0.006 if i else 0), y, p[2] - 0.006) for i, p in enumerate(SECTION)] for y in (SEAM - g, SEAM + g)]), "rubber", flip=True)
    top = SECTION[0]
    ridge = V(RIDGE, 0, top[2] + 0.012)

    def profile(y):
        f = min(hollow(y), ridge[2] - 0.004)
        return [V(top[0], y, top[2]), V(RIDGE, y, ridge[2]), V(RIDGE - 0.02, y, max(ridge[2] - 0.012, f)), V(0.80, y, f), V(0, y, f + 0.008)]

    for y, y2 in ((ys[0], -7.3), (-7.3, ys[1])):
        for (a, b), (c, d) in zip(zip(profile(y), profile(y)[1:]), zip(profile(y2), profile(y2)[1:])):
            m.add([a, c, d, b], "paint", isl="roof")
    prof = profile(ys[1])
    # The rear edge of the front, above the hollow
    pts = [upper(x, S_END) for x in np.linspace(0, MASK, 8)]
    for a, b in zip(pts, pts[1:]):
        lo = lambda p: V(p[0], SEAM + g, p[2] - 0.05)
        m.add([lo(a), lo(b), b, a][::-1], "rubber")
    # The end of the shoulder towards the roof of the machine room
    end = [V(p[0], CAB_END, p[2]) for p in SECTION[::-1]] + [V(p[0], CAB_END, p[2]) for p in prof[1:]] + [V(0, CAB_END, 3.2), V(SIDE, CAB_END, 3.2)]
    pts, tris = triangulate([(p[0], p[2]) for p in end])
    for t in tris:
        m.add([V(pts[i][0], CAB_END, pts[i][1]) for i in t][::-1], "paint", isl="roof", uv="flat")
    # Bolted covers
    for x in (0.55,):
        for y in (-7.55, -6.35):
            m.box((x - 0.05, y - 0.05, hollow(y) - 0.02), (x + 0.05, y + 0.05, hollow(y) + 0.02), "underframe", tint=GREY, skip="-z")


def cheeks(m):
    m.grid(CHEEK, "paint", isl="side", flip=True)


# ---- What can be seen through the glass, until there is a real cab

def interior(m):
    """Walls, desk and seats, dark. Seen from inside, the outer skin has no back."""
    c = (0.10, 0.105, 0.11)
    d = 0.045
    inn = lambda f: offset(f, -d)
    back, floor, ceiling = -6.02, 1.62, 3.66
    m.surface(inn(upper), [(-MASK, 0.02), (MASK, 0.02), (MASK, S_END), (-MASK, S_END)], "interior", holes=[inset(p, -0.004) for p in panes()] + [rect(-LAMP_BOX[0], LAMP_BOX[1], LAMP_BOX[0], LAMP_BOX[2])], step=(0.3, 0.3), flip=True, tint=c)

    def half(h):
        n = len(CHEEK)
        P = CHEEK[:, ::2].copy()
        P[..., 0] -= d
        P[..., 1] += d * 0.6
        P[..., 2] -= d * 0.5
        h.grid(P[::2] if n % 2 else P, "interior", tint=c)
        s = np.array([[V(p[0] - d, y, p[2] - d * 0.5) for p in SECTION[::2]] for y in (SEAM - 0.05, back)])
        h.grid(s, "interior", tint=c)
        line = [(-8.62, floor), (back, floor), (back, SHOULDER), (SEAM, SHOULDER)] + SIDE_LINE[::-1][1:]
        win = inset(rect(*DOOR_WINDOW, 0.07, 4), 0.03)
        h.surface(lambda y, z: V(SIDE - d, y, z), line, "interior", holes=[win], step=(9, 9), flip=True, tint=c)
        # The ceiling as wide as the roof there, and up to the front, which is higher
        arch = sorted((p[0] - d, p[2] - d * 0.5) for p in SECTION if p[0] > d)
        x = float(np.interp(-ceiling, [-q[1] for q in arch], [q[0] for q in arch]))
        h.add([V(0, back, ceiling), V(x, back, ceiling), V(x, SEAM - 0.06, ceiling), V(0, SEAM - 0.06, ceiling)], "interior", tint=c)
        over = [V(q, SEAM - 0.06, z) for q, z in [(0.0, arch[0][1])] + arch if z > ceiling]
        for q, w in zip(over, over[1:] + [V(x, SEAM - 0.06, ceiling)]):
            f = [V(q[0], q[1], ceiling), V(w[0], w[1], ceiling), w, q]
            h.add(f if newell(np.array(f))[1] < 0 else f[::-1], "interior", tint=c)
        # A seat
        for dx in (0,):
            x, y = 0.62, -7.35
            h.box((x - 0.25, y - 0.25, 2.05), (x + 0.25, y + 0.25, 2.17), "interior", 0.03, tint=DARK)
            h.box((x - 0.24, y + 0.2, 2.17), (x + 0.24, y + 0.32, 2.85), "interior", 0.03, tint=DARK)
            h.box((x - 0.15, y + 0.2, 2.86), (x + 0.15, y + 0.29, 3.05), "interior", 0.03, tint=DARK)
            h.box((x - 0.08, y - 0.08, floor), (x + 0.08, y + 0.08, 2.05), "interior", tint=DARK)

    both(m, half)
    m.add([V(-1.37, back, floor), V(1.37, back, floor), V(1.37, back, 3.33), V(1.10, back, 3.72), V(-1.10, back, 3.72), V(-1.37, back, 3.33)], "interior", tint=c)
    m.add([V(-1.38, back, floor), V(-1.38, -8.45, floor), V(1.38, -8.45, floor), V(1.38, back, floor)], "interior", tint=DARK)
    # The desk
    desk = [(-8.70, floor), (-8.15, floor), (-8.15, 2.28), (-8.38, 2.42), (-8.62, 2.47), (-8.70, 2.52), (-8.90, 2.50)]
    m.prism(desk, "interior", (-1.0, 0, 0), (0, 1, 0), (0, 0, 1), 2.0, 0.0, tint=(0.05, 0.052, 0.056))


def build(m, inside_m):
    """One end of the vehicle, the one towards -Y, up to the middle."""
    front(m)
    both(m, cheeks)
    both(m, side)
    both(m, cab_roof)
    interior(inside_m)
