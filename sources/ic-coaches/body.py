"""The body of the coaches: walls with windows and doors, roof, ends with the gangway."""
import math
import numpy as np
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.075, 0.077, 0.080), (0.035, 0.036, 0.038), (0.012, 0.012, 0.013)
FRAME_TINT, LIGHT = (0.30, 0.31, 0.32, 0.6), (0.52, 0.53, 0.53)
WHITE = (0.72, 0.72, 0.70)
ROUND = 0.10  # radius of the corners of the body

# ---- The cross-section: from the upper edge of the wall to the middle of the roof

_t = np.linspace(0, math.pi / 2, 200)
_p = 2 / 2.2
_x, _z = HALF * np.cos(_t) ** _p, WALL_TOP + (TOP - WALL_TOP) * np.sin(_t) ** _p
_l = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_x), np.diff(_z)))])
GIRTH = _l[-1]


def across(l):
    """The point (x, z) of the roof that is l away from the upper edge of the wall, and its normal."""
    e = 1e-3
    p = lambda q: V(np.interp(q, _l, _x), np.interp(q, _l, _z))
    d = p(min(l + e, GIRTH)) - p(max(l - e, 0))
    return p(l), unit(V(d[1], -d[0]))


def arc(x, z):
    """How far from the middle of the roof a point is, along the roof."""
    return GIRTH - float(np.interp(z, _z, _l) if z < 3.9 else np.interp(-abs(x), -_x, _l))


EDGE_L = float(np.interp(3.45, _z, _l))  # up to here the roof is in the pictures of the sides
STEPS = [0.0, EDGE_L * 0.33, EDGE_L * 0.66, EDGE_L] + [EDGE_L + (GIRTH - EDGE_L) * k for k in (0.10, 0.20, 0.31, 0.44, 0.60, 0.80, 1.0)]


def taper(y):
    """Half the width of the body at the place y."""
    return HALF - NARROW * max(0.0, (abs(y) - TAPER) / (END - TAPER))


def section(y, inwards=0.0):
    """Points of one half (x > 0) from the wall to the middle of the roof."""
    out = []
    for l in STEPS:
        p, n = across(l)
        p = p - n * inwards
        out.append(V(p[0] - (HALF - taper(y)) * min(1, p[0] / 1.2), y, p[1]))
    out[-1][0] = 0.0
    return out


def end_stations(s):
    """Places along the coach towards the end s, with how far the round corner pulls the body inwards."""
    out = [(s * TAPER, 0.0), (s * (END - ROUND), 0.0)]
    for a in np.linspace(0, math.pi / 2, 4)[1:]:
        out.append((s * (END - ROUND + ROUND * math.sin(a)), ROUND * (1 - math.cos(a))))
    return out


def roof(m, y0, y1, ends=()):
    """From y0 to y1, x to both sides. The part near the walls belongs to the pictures of the sides, which are cut at y = 0."""
    st = [(y0, 0.0), (y1, 0.0)] if y0 < y1 else []
    if -1 in ends:
        st = end_stations(-1)[::-1] + [q for q in st if q[0] > -TAPER + 0.01]
    if 1 in ends:
        st = [q for q in st if q[0] < TAPER - 0.01] + end_stations(1)
    if not any(abs(q[0]) < 1e-6 for q in st) and st[0][0] < 0 < st[-1][0]:
        st = sorted(st + [(0.0, 0.0)])
    P = np.array([section(y, d) for y, d in st])
    for s in (-1, 1):
        Q = P * V(s, 1, 1)
        m.grid(Q[:, :4], "paint", isl="side", flip=s < 0)
        m.grid(Q[:, 3:], "paint", isl="roof", flip=s < 0)


# ---- Walls

def pane(m, f, line, frame=True, hopper=False, milk=False):
    """A window in a hole with this outline: a slim frame of aluminium, a black seal, and the glass."""
    line = ccw(line)
    edge, seal, glass = inset(line, 0.012), inset(line, 0.030), inset(line, 0.046)
    g = offset_x(f, -0.003)
    if frame:
        # From outside to inside: black rubber, the light frame, black rubber again
        m.surface(offset_x(f, 0.003), line, "rubber", holes=[edge], step=(9, 9))
        m.surface(offset_x(f, 0.005), edge, U, holes=[seal], step=(9, 9), tint=LIGHT)
        m.rim(offset_x(f, 0.004), line, "rubber", 0.010, inward=False)
    m.surface(g, seal if frame else line, "rubber", holes=[glass], step=(9, 9))
    y0, z0 = np.min(glass, 0)
    y1, z1 = np.max(glass, 0)
    if hopper:
        # The upper part tilts inwards
        cut = z1 - 0.27 * (z1 - z0)
        m.surface(offset_x(f, 0.002), rect(y0 - 0.01, cut - 0.022, y1 + 0.01, cut + 0.022), U, step=(9, 9), tint=LIGHT)
    m.surface(offset_x(f, -0.008), glass, "milk" if milk else "glass", step=(9, 9))
    m.rim(offset_x(f, -0.003), glass, "rubber", 0.03)


def offset_x(f, d):
    def g(a, b):
        p = f(a, b)
        return V(p[0] + math.copysign(d, p[0]), p[1], p[2])
    return g


def window(y, w=WINDOW[0], z0=WINDOW[1], z1=WINDOW[2], r=0.085):
    return rect(y - w / 2, z0, y + w / 2, z1, r, 3)


def on(m, s, build):
    """Shapes are made for x > 0 with f(y, z) and put to the side s."""
    a = Mesh()
    build(a)
    m.extend(a, None if s > 0 else MIRROR_X)


def wall(m, s, y0, y1, holes, door=None):
    """A flat piece of the side s from y0 to y1, above the sole. holes: (outline, options for the pane). door: a door in it, as measures."""
    f = lambda y, z: V(HALF, y, z)

    def build(a):
        # A window may lie across the end of a piece, where the picture of the side is cut. Then the piece goes around its half.
        cuts, ends = [], {y0: [], y1: []}
        for w, _ in holes:
            low, high = min(p[0] for p in w), max(p[0] for p in w)
            for y in (y0, y1):
                if low < y < high:
                    z0, z1 = min(p[1] for p in w), max(p[1] for p in w)
                    part = sorted([p for p in w if (p[0] < y if y == y1 else p[0] > y)], key=lambda p: math.atan2(p[1] - (z0 + z1) / 2, abs(p[0] - y)))
                    ends[y] = [(y, z0), *part, (y, z1)]
                    break
            else:
                if y0 < low and high < y1:
                    cuts.append(w)
        line = [(y0, SOLE)]
        if door:
            line += [(door[0], SOLE), (door[0], door[3]), (door[2], door[3]), (door[2], SOLE)]
        line += [(y1, SOLE), *ends[y1], (y1, WALL_TOP), (y0, WALL_TOP), *ends[y0][::-1]]
        a.surface(f, line, "paint", holes=cuts, isl="side", step=(99, 99))
        for w, options in holes:
            if y0 < np.mean([p[0] for p in w]) <= y1:
                pane(a, f, w, **options)

    on(m, s, build)


def display(m, s, y):
    """The screen that shows where the train goes: black glass in a white frame screwed onto the wall [3], and in its middle the lights."""
    f = lambda a, b: V(HALF, a, b)

    def build(a):
        line = rect(y - 0.31, 1.25, y + 0.31, 1.68, 0.02, 2)
        glass = rect(y - 0.255, 1.305, y + 0.255, 1.625)  # not an inset: the round corners are smaller than the frame is wide
        a.surface(offset_x(f, 0.014), line, U, holes=[glass], step=(9, 9), tint=WHITE)
        a.rim(offset_x(f, 0.014), line, U, 0.016, tint=WHITE, inward=False)
        a.surface(offset_x(f, 0.006), glass, "rubber", step=(9, 9))
        a.rim(offset_x(f, 0.014), glass, "rubber", 0.008)

    on(m, s, build)
    # The field with the lights is smaller than the glass [5]. The picture is upright and not mirrored on both sides.
    w, h = SIGN
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    q = [V(s * (HALF + 0.0095), y + s * a * w / 2, 1.465 + b * h / 2) for a, b in corners]
    m.add(q, "sign", uv=[((a + 1) / 2, (b + 1) / 2) for a, b in corners])


def board(m, s, y):
    """The frame for a board with the names of the stations, empty [3]."""
    f = lambda a, b: V(HALF, a, b)

    def build(a):
        line = rect(y - 0.64, 1.12, y + 0.64, 1.51, 0.05, 2)
        edge, inner = inset(line, 0.012), inset(line, 0.034)
        a.surface(offset_x(f, 0.006), line, "rubber", holes=[edge], step=(9, 9))
        a.rim(offset_x(f, 0.006), line, "rubber", 0.008, inward=False)
        a.surface(offset_x(f, 0.008), edge, U, holes=[inner], step=(9, 9), tint=LIGHT)
        a.surface(offset_x(f, 0.004), inner, U, step=(9, 9), tint=(0.30, 0.30, 0.29))

    on(m, s, build)


def bent(y, z):
    """Below the sole the skirt bends inwards [3]."""
    d = max(0.0, SOLE - 0.08 - z)
    return V(taper(y) - 1.0 * d * d, y, z)


def skirt(m, s, y0, y1, slope0=0.0, slope1=0.0, grilles=(), low=SKIRT):
    """The wall below the sole between the bogies. slope: how far its lower corner is pulled in at the ends. grilles: y0, y1 of openings."""
    zs = np.linspace(SOLE, low, 6)
    f = lambda y, z: bent(y, z)

    def build(a):
        cuts = [rect(p, 0.60, q, 0.82, 0.015, 1) for p, q in grilles]
        ys = sorted({y0 + slope0, y1 - slope1, 0.0} | {v for q in grilles for v in (q[0] - 0.05, q[1] + 0.05)}) if y0 < 0 < y1 else [y0 + slope0, y1 - slope1]
        # Pieces along the coach; those with a grating are cut
        for p, q in zip(ys, ys[1:]):
            if q - p < 1e-6:
                continue
            c = [w for w, g in zip(cuts, grilles) if p <= g[0] and g[1] <= q]
            a.surface(f, [(p, low), (q, low), (q, SOLE), (p, SOLE)], "paint", holes=c, step=(99, 0.09), isl="side")
        for k, e in ((slope0, y0), (slope1, y1)):
            if k > 0:
                d = 1 if e == y0 else -1
                a.surface(f, [(e, SOLE), (e + d * k, low), (e + d * k, SOLE)], "paint", step=(99, 0.09), isl="side")
        for (p, q), w in zip(grilles, cuts):
            a.rim(f, w, U, 0.04, tint=DARK)
            n = len(a.faces)
            a.surface(lambda y, z: f(y, z) - V(0.02, 0, 0), w, "grille", step=(99, 0.09))
            a.faces[n:] = [(P, N, mt, None, None, [(c[2] * 16, c[1]) for c in P]) for P, N, mt, *_ in a.faces[n:]]
        # The lower edge goes inwards, so that the wall has a thickness
        x = f(0, low)[0]
        a.add([V(x, y0 + slope0, low), V(x - 0.30, y0 + slope0, low), V(x - 0.30, y1 - slope1, low), V(x, y1 - slope1, low)], U, tint=GREY)

    on(m, s, build)


def bulkheads(m, y0, y1, low=SKIRT):
    """Closes the space between the skirts: its underside and the two walls towards the bogies."""
    x = HALF - 0.42
    m.add([V(-x, y0, low + 0.03), V(-x, y1, low + 0.03), V(x, y1, low + 0.03), V(x, y0, low + 0.03)], U, tint=DARK)
    for y, d in ((y0, 1), (y1, -1)):
        w = [V(-HALF + 0.02, y, SOLE), V(HALF - 0.02, y, SOLE), V(HALF - 0.16, y + d * 0.04, low), V(-HALF + 0.16, y + d * 0.04, low)]
        m.add(w[::-1] if d > 0 else w, U, tint=DARK)
    # Beams, tanks and pipes that stick out below
    for a, b in ((y0 + 0.9, y0 + 2.6), (y1 - 3.4, y1 - 1.2)):
        m.box((-0.62, a, low - 0.10), (0.62, b, low + 0.03), U, 0.02, tint=GREY, skip="+z")
    for px in (-0.86, 0.86):
        m.cyl((px, y0 + 0.2, low - 0.01), (px, y1 - 0.2, low - 0.01), 0.022, U, 6, caps=False, tint=GREY)


def end_wall_side(m, s, e):
    """The side at the end e with the door for the passengers, up to the round corner."""
    f = lambda y, z: V(taper(y), y, z)
    y = lambda q: e * q

    def build(a):
        # The apron goes on over the wheel of the bogie
        q0, q1 = sorted((y(APRON_END), y(TAPER)))
        a.surface(f, [(q0, APRON), (q1, APRON), (q1, SOLE), (q0, SOLE)], "paint", isl="side", step=(99, 99))
        a.add(([f(q0, APRON), f(q0, SOLE), f(q0, SOLE) - V(0.1, 0, 0), f(q0, APRON) - V(0.1, 0, 0)] if e > 0 else
               [f(q1, APRON), f(q1, APRON) - V(0.1, 0, 0), f(q1, SOLE) - V(0.1, 0, 0), f(q1, SOLE)]), U, tint=GREY)
        line = [(y(TAPER), APRON), (y(CUT[0]), APRON), (y(CUT[0]), 1.10), (y(END - ROUND), CUT[1]), (y(END - ROUND), WALL_TOP), (y(TAPER), WALL_TOP)]
        line = rounded(line, [0, 0.03, 0.10, 0.06, 0, 0], 3)
        door = [(y(DOOR[0]), DOOR[1]), (y(DOOR[2]), DOOR[1]), (y(DOOR[2]), DOOR[3]), (y(DOOR[0]), DOOR[3])]
        a.surface(f, line, "paint", holes=[rounded(door, 0.02, 1)], isl="side", step=(99, 99))
        # The edge around the cut-out for the buffers, in grey
        cut = ccw(line)
        for p, q in zip(cut, cut[1:] + cut[:1]):
            if min(abs(p[0]), abs(q[0])) > CUT[0] - 0.12 and max(p[1], q[1]) <= CUT[1] + 0.01:
                w = [f(*p), f(*q), f(*q) - V(0.12, 0, 0), f(*p) - V(0.12, 0, 0)]
                a.add(w[::-1], U, tint=GREY)
        entrance(a, f, y, DOOR, DOOR_WINDOW)
        # The round corner with the lamp for the tail signal in it
        n = 4
        P = [[V(taper(y(END - ROUND)) - ROUND * (1 - math.cos(t)), y(END - ROUND + ROUND * math.sin(t)), z) for z in (CUT[1], WALL_TOP)] for t in np.linspace(0, math.pi / 2, n)]
        a.grid(P, "paint", isl="side", flip=e < 0)

    on(m, s, build)


def entrance(a, f, y, place, glass):
    """The door for the passengers: one leaf that swings out, its window, handle, and the steps that fold out below it."""
    y0, z0, y1, z1 = place
    g = offset_x(f, -0.010)
    out = [(y(y0), z0), (y(y1), z0), (y(y1), z1), (y(y0), z1)]
    leaf = rounded([(y(y0 + 0.012), z0 + 0.008), (y(y1 - 0.035), z0 + 0.008), (y(y1 - 0.035), z1 - 0.012), (y(y0 + 0.012), z1 - 0.012)], 0.02, 1)
    a.surface(offset_x(f, -0.016), out, "rubber", holes=[leaf], step=(9, 9))
    a.rim(f, rounded(out, 0.02, 1), "rubber", 0.018)
    w0, wz0, w1, wz1 = glass
    win = rounded([(y(w0), wz0), (y(w1), wz0), (y(w1), wz1), (y(w0), wz1)], 0.10, 3)
    a.surface(g, leaf, "paint", holes=[win], isl="side", step=(99, 99))
    pane(a, g, win, frame=False)
    # Handle in its hollow, a push button below the window, hinges
    h = lambda q, z, d: offset_x(f, d)(y(q), z)
    x = taper(y((y0 + y1) / 2))
    q = y(y0 + 0.115)
    a.box((x - 0.03, q - 0.045, 1.50), (x + 0.004, q + 0.045, 1.74), U, tint=(0.42, 0.42, 0.41))
    a.box((x + 0.004, q - 0.018, 1.54), (x + 0.022, q + 0.018, 1.70), U, tint=(0.50, 0.03, 0.02))
    for z in (0.95, 1.85, 2.95):
        q = y(y1 - 0.02)
        a.cyl((taper(q) - 0.004, q, z - 0.05), (taper(q) - 0.004, q, z + 0.05), 0.014, U, 8, tint=GREY)
    # Steps: a frame with bars across, folded up below the door, and the fixed step behind it
    q0, q1 = sorted((y(y0 + 0.03), y(y1 - 0.03)))
    a.box((1.02, q0, 0.36), (1.30, q1, 0.385), U, tint=GREY)
    a.box((1.00, q0, 0.62), (1.24, q1, 0.645), U, tint=GREY)
    for q in (q0, q1):
        a.box((1.00, q - 0.012, 0.34), (1.32, q + 0.012, 0.70), U, tint=GREY)
    for z in np.linspace(0.42, 0.60, 6):
        a.box((1.300 + (z - 0.42) * 0.25, q0 + 0.02, z - 0.006), (1.322 + (z - 0.42) * 0.25, q1 - 0.02, z + 0.006), U, tint=(0.17, 0.172, 0.175))
    a.cyl((1.335, q0 - 0.03, 0.395), (1.335, q1 + 0.03, 0.395), 0.016, U, 8, tint=FRAME_TINT)


# ---- The end with the gangway

def end(m, e):
    """The end wall at e * END: seen from outside, x to the right for e > 0 is -x. Built for e = 1 and turned."""
    a = Mesh()
    top = section(END, ROUND)
    half = [(p[0], p[2]) for p in top]
    w = half[0][0]
    outline = [(-w, CUT[1])] + [(-x, z) for x, z in half[:-1]] + [half[-1]] + [(x, z) for x, z in half[::-1][1:]] + [(w, CUT[1])]
    gate = rect(-0.56, CUT[1] - 0.02, 0.56, 3.30)
    gate[0], gate[1] = (-0.56, CUT[1] + 0.001), (0.56, CUT[1] + 0.001)
    f = lambda x, z: V(x, END, z)
    a.surface(f, outline, "paint", holes=[gate], step=(99, 99), isl="end", flip=True)
    # The gangway: a dark frame, the two leaves of the sliding door set back, a bridge plate
    a.rim(f, gate, U, 0.30, tint=DARK, flip=True)
    a.add([V(0.56, END - 0.30, CUT[1]), V(-0.56, END - 0.30, CUT[1]), V(-0.56, END - 0.30, 3.30), V(0.56, END - 0.30, 3.30)], U, tint=(0.17, 0.20, 0.24))
    a.box((-0.008, END - 0.30, CUT[1]), (0.008, END - 0.292, 3.30), U, tint=BLACK, skip="-y")
    for s in (-1, 1):
        a.prism(rect(-0.15, 2.05, 0.15, 2.95, 0.06, 2), U, (s * 0.28, END - 0.30, 0), (-1, 0, 0), (0, 0, 1), 0.006, tint=BLACK, back=False)
    # Rubber bulges: thick tubes beside and above the door
    r = 0.105
    y = LENGTH / 2 - r + 0.004
    for s in (-1, 1):
        a.cyl((s * 0.665, y, 1.12), (s * 0.665, y, 3.26), r, "rubber", 14)
        # What holds them
        a.box((s * 0.56, END - 0.02, CUT[1]), (s * 0.78, y, 3.26), U, tint=DARK, skip="-y")
    # The roll above hangs over both, a little bent down at its ends
    a.tube([(-0.90, y, 3.315), (-0.80, y, 3.355), (-0.5, y, 3.37), (0.5, y, 3.37), (0.80, y, 3.355), (0.90, y, 3.315)], r, "rubber", 14)
    a.box((-0.80, END - 0.02, 3.28), (0.80, y, 3.42), U, tint=DARK, skip="-y")
    # The plate that is let down as a bridge stands upright in front of the door
    a.box((-0.50, END - 0.20, CUT[1]), (0.50, END - 0.17, 1.78), U, 0.012, tint=(0.09, 0.092, 0.095))
    a.box((-0.62, END - 0.02, CUT[1] - 0.05), (0.62, LENGTH / 2 - 0.01, CUT[1] + 0.02), U, tint=GREY)
    # Lamps for the tail signal, and the holder above them
    for s in (-1, 1):
        a.lathe([(0.085, 0), (0.085, 0.03), (0.072, 0.036)], U, (s * 1.02, END, 1.72), (0, 1, 0), 16, 30, tint=GREY)
        a.lathe([(0.072, 0.030), (0.05, 0.042), (0, 0.047)], "light_tail", (s * 1.02, END, 1.72), (0, 1, 0), 16, 60)
        a.box((s * 1.02 - 0.05, END, 1.92), (s * 1.02 + 0.05, END + 0.02, 2.0), U, tint=GREY)
        # Handrails for the shunter
        a.tube([(s * 1.24, END, 1.40), (s * 1.24, END + 0.06, 1.44), (s * 1.24, END + 0.06, 1.86), (s * 1.24, END, 1.90)], 0.012, U, 6, caps=False, tint=GREY)
        # Cables for the heating and the control of the train
        a.box((s * 0.93 - 0.06, END - 0.05, 1.26), (s * 0.93 + 0.06, END + 0.05, 1.38), U, tint=GREY)
    m.extend(a, None if e > 0 else TURN)


# ---- What closes the body

def floor(m, y0, y1, z=SOLE + 0.015):
    """The underside of the body above the bogies."""
    x = HALF - 0.004
    m.add([V(-x, y0, z), V(-x, y1, z), V(x, y1, z), V(x, y0, z)], U, tint=DARK)
    for s in (-1, 1):
        m.box((s * 1.05, y0, z - 0.03), (s * 1.12, y1, z), U, tint=DARK, skip="+z")
