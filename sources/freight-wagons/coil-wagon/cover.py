"""The tarpaulin of the coil wagon on its hoops: its cross-section, where it lies in `paint`, the cloth itself and its folds.

The cross-section is that of the end walls in the photos [2] of wagon.py: upright sides, a shoulder, a flat crown. All radii are estimates that
keep the height of 4.05 m and stay within the gauge G1.
"""
import math
import numpy as np
from shapes import *
from textures import LEFT, RIGHT, noise

HALF, TOP, LOW = 1.44, 4.05, 1.03  # half the width, height, lower edge
SHOULDER, CROWN = 0.50, 1.90  # radii
CX = HALF - SHOULDER
CZ = TOP - CROWN + math.sqrt((CROWN - SHOULDER) ** 2 - CX ** 2)  # the middle of the shoulder, where the upright part ends
TURN_AT = math.atan2(CZ - (TOP - CROWN), CX)
V1 = CZ + SHOULDER * TURN_AT
ARC = V1 + CROWN * (math.pi / 2 - TURN_AT)  # from the lower edge over the skin to the middle of the roof; upright parts keep their height
END = 5.33  # the cover ends here on both sides
BAYS = 10  # nine hoops between the two at the ends [2]
PITCH = 2 * END / BAYS


def outline(v, out=0.0):
    """Place (x, z) and direction outwards on the side x > 0, v metres along the skin. Beyond ARC it goes on to the other side."""
    if v > ARC:
        (x, z), (a, b) = outline(2 * ARC - v, out)
        return (-x, z), (-a, b)
    if v <= CZ:
        return (HALF + out, v), (1.0, 0.0)
    if v <= V1:
        t = (v - CZ) / SHOULDER
        c, s = math.cos(t), math.sin(t)
        return (CX + (SHOULDER + out) * c, CZ + (SHOULDER + out) * s), (c, s)
    t = TURN_AT + (v - V1) / CROWN
    c, s = math.cos(t), math.sin(t)
    return ((CROWN + out) * c, TOP - CROWN + (CROWN + out) * s), (c, s)


def arch(out=0.0, low=LOW, steps=(3, 5)):
    """The whole outline as a line from the lower edge at x > 0 over the roof to the other one."""
    v = [low, *np.linspace(CZ, V1, steps[0] + 1), *np.linspace(V1, ARC, steps[1] + 1)[1:]]
    half = [outline(k, out)[0] for k in v]
    return half + [(-x, z) for x, z in half[-2::-1]]


def skin(s):
    """Points of the cover as they lie in `paint`: s = 1 for the left side."""
    def to(p):
        x, z = np.abs(p[:, 0]), p[:, 2]
        a = np.arctan2(z - CZ, x - CX)
        b = np.arctan2(z - (TOP - CROWN), x)
        v = np.where(z <= CZ, z, np.where(b < TURN_AT, CZ + SHOULDER * a, V1 + CROWN * (b - TURN_AT)))
        return np.stack([s * p[:, 1], v], 1)
    return to


_random = np.random.default_rng(4)
SLACK, LEAN = _random.uniform(0.7, 1.25, (BAYS, 2)), _random.uniform(-0.14, 0.14, BAYS)


def tight(y, v):
    """How far the cloth stands out at this place: it is pulled over the hoops and sinks in a little between them."""
    k = min(int((y + END) / PITCH), BAYS - 1)
    t = (y + END) / PITCH - k
    side = v > ARC
    h = min(v, 2 * ARC - v)
    t = min(max(t + LEAN[k] * 4 * t * (1 - t), 0), 1)
    depth = 0.010 + 0.022 * smooth(1.6, CZ, h) + 0.010 * smooth(V1, ARC, h)
    sag = (4 * t * (1 - t)) ** 0.75 * depth * SLACK[k, int(side)]
    # Long and shallow waves of the hanging part
    wave = 0.005 * math.sin(2.1 * y + 1.3 * h + 2.0 * side) * smooth(LOW, LOW + 0.5, h) * (1 - smooth(CZ - 0.3, V1, h)) * 4 * t * (1 - t)
    return -sag + wave


def cloth(m, layout, place, rows, around, lift):
    """
    The cover as a net. `rows`: ways along the whole tarpaulin; `place` gives the y on the wagon for it; `lift(y, v)` how far it stands out.
    """
    def at(y, v):
        (x, z), (a, b) = outline(v)
        d = lift(y, v)
        return V(x + a * d, place(y), z + b * d)

    def normal(y, v, e=0.02):
        y0, y1, v0, v1 = max(y - e, -END), min(y + e, END), max(v - e, LOW), min(v + e, 2 * ARC - LOW)
        return unit(np.cross(at(y1, v) - at(y0, v), at(y, v1) - at(y, v0)))

    P = np.array([[at(y, v) for v in around] for y in rows])
    N = np.array([[normal(y, v) for v in around] for y in rows])
    flat = np.array([[V(outline(v)[0][0], y, outline(v)[0][1]) for v in around] for y in rows])
    for i in range(len(rows) - 1):
        for j in range(len(around) - 1):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            p, n = [P[q] for q in c], [N[q] for q in c]
            side = "left" if (around[j] + around[j + 1]) / 2 < ARC else "right"
            m.add(p, "paint", n, uv=layout.place(side, [flat[q] for q in c], None))


def ways(n_side, n_shoulder, n_crown):
    half = [*np.linspace(LOW, CZ, n_side + 1), *np.linspace(CZ, V1, n_shoulder + 1)[1:], *np.linspace(V1, ARC, n_crown + 1)[1:]]
    return half + [2 * ARC - v for v in half[-2::-1]]


def closed(m, layout):
    rows = [-END + PITCH * (k + t) for k in range(BAYS) for t in (0, 0.08, 0.34, 0.66, 0.92)] + [END]
    cloth(m, layout, lambda y: y, rows, ways(4, 4, 5), tight)


FROM = 2.95  # where the cover ends when it is pushed together


def pushed(y):
    """Where a place of the closed cover is when it is pushed to the rear end."""
    return FROM + (y + END) * (END - FROM) / (2 * END)


def bundle(m, layout):
    """Pushed together: between the hoops the cloth hangs inwards in deep folds."""
    def lift(y, v):
        k = min(int((y + END) / PITCH), BAYS - 1)
        t = (y + END) / PITCH - k
        h = min(v, 2 * ARC - v)
        return -(4 * t * (1 - t)) ** 0.8 * (0.10 + 0.05 * smooth(2.0, TOP, h)) * (0.8 + 0.3 * SLACK[k, int(v > ARC)] - 0.15)
    rows = [-END + PITCH * (k + t) for k in range(BAYS) for t in (0, 0.2, 0.5, 0.8)] + [END]
    cloth(m, layout, pushed, rows, ways(1, 3, 3), lift)
    # From inside one sees the folds between the hoops
    line = [outline(v, -0.16)[0] for v in ways(1, 2, 3)]
    for k in range(BAYS):
        a, b = pushed(-END + PITCH * k), pushed(-END + PITCH * (k + 1))
        for p, q in zip(line, line[1:]):
            f = [V(p[0], a, p[1]), V(q[0], a, q[1]), V(q[0], b, q[1]), V(p[0], b, p[1])]
            m.add(f, "underframe", tint=(0.055, 0.055, 0.058) if k % 2 else (0.040, 0.040, 0.042))


def relief(r):
    """Seams and fine folds of the cloth for the normal map."""
    for k, side in enumerate(("left", "right")):
        s = 1 - 2 * k

        def folds(u, v):
            # Folds that hang down, others that run from the hoops at the shoulder, and a slight unevenness everywhere
            u, v = np.broadcast_arrays(u, v)
            p = lambda a, b, c: np.stack([u * a, v * b, np.full_like(u, c + 7.0 * k)], -1)
            t = (u * s + END) / PITCH % 1
            near = 1 - np.abs(2 * t - 1)
            upright = np.clip((CZ + 0.1 - v) / 0.5, 0, 1)
            hang = (noise(p(26, 0.55, 1), 1.0, 1) - 0.5) * 0.0011 + (noise(p(9, 0.8, 2), 1.0, 2) - 0.5) * 0.0036
            lean = (noise(p(0, 0, 3) + np.stack([(u - 0.5 * np.abs(t - 0.5) * v) * 7, v * 2.2 + u * 1.5, 0 * u], -1), 1.0, 3) - 0.5) * 0.0045
            shoulder = np.exp(-((v - CZ - 0.05) / 0.28) ** 2)
            hem = np.exp(-((v - LOW) / 0.20) ** 2)
            pull = (noise(p(15, 3.0, 4), 1.0, 4) - 0.5) * 0.0035
            soft = (noise(p(3.5, 3.5, 5), 1.0, 5) - 0.5) * 0.0045
            return hang * (0.35 + 0.65 * upright) * (0.5 + 0.5 * near) + lean * shoulder + pull * hem + soft

        r.field(side, folds)
        for i in range(1, BAYS):
            y = -END + PITCH * i
            # The cloth is doubled where it is fixed to a hoop
            r.field(side, lambda u, v, y=y: 0.0016 * np.clip((0.045 - np.abs(u - y)) / 0.007, 0, 1))
            for a in (-0.034, 0.034):
                r.line(side, (y + a, LOW), (y + a, ARC), 0.006, -0.0012)
        for z, d in ((LOW + 0.085, -0.0018), (LOW + 0.10, 0.0010), (2.06, 0.0012), (CZ + 0.75, 0.0012)):  # hem, and welds between the lengths of cloth
            r.line(side, (-END, z), (END, z), 0.008, d)
