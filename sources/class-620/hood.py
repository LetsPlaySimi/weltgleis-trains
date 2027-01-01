"""The front hood of the driving cars. Each horizontal cut is a curve through ten nodes, from the middle of the front to the side.

The nodes come from two such curves, one at the height of the coupler and one at the height of the roof. Between them, the shape changes smoothly.
The profile in the middle and the two curves were measured in the photos [3] and in the drawing [2], see measures.py.
"""
import math
import numpy as np
from measures import *
from section import EDGE, MID, ROOF_STEPS, offset, s_of, section
from shapes import *

# The profile in the middle: z, y
_profile = spline([(0.30, -13.10), (0.62, -13.18), (1.10, -13.198), (1.45, -13.20), (1.62, -13.185), (1.80, -13.13), (1.90, -13.055), (2.05, -12.985), (2.21, -12.90), (2.48, -12.745),
                   (2.73, -12.56), (3.07, -12.31), (3.35, -12.10), (3.51, -11.975), (3.64, -11.80), (3.72, -11.68), (3.776, -11.58), (3.83, -11.40), (3.865, -11.18), (3.89, -10.80)])
_q = np.array([_profile(t) for t in np.linspace(0, 1, 1200)])
def width(z):
    return section(s_of(z))[0]


# Nodes: x, and how far behind the middle of the front
_low = np.array([(0, 0), (0.50, 0.075), (0.863, 0.175), (1.10, 0.345), (1.22, 0.54), (1.285, 0.71), (1.32, 1.02), (1.355, 1.54), (1.37, 1.99), (1.375, 2.60)])
_high = np.array([(0, 0), (0.58, 0.06), (1.128, 0.24), (1.315, 0.43), (1.352, 0.56), (1.362, 0.68), (1.366, 0.92), (1.370, 1.20), (1.374, 1.60), (1.375, 2.00)])
GLASS_EDGE, STRIP = 2.0, 3.0  # the nodes at the edge of the windscreen and at the outer edge of the red strip beside it
_fine = np.linspace(0, 9, 721)


def _edges(z):
    """Half of the width of the windscreen and of the front with the red strips, at the height z. Both edges are straight lines in the photo from the front [3]."""
    a = np.interp(z, (1.873, 3.51, 3.64), (0.863, 1.033, 1.048))
    b = np.interp(z, (1.60, 1.873, 3.64), (1.10, 1.115, 1.165))
    k = SIDE / width(z) * (width(z) / 1.193 if z > 3.64 else 1)
    return a * k, b * k


def middle(z):
    """y of the front at the height z."""
    return float(np.interp(z, _q[:, 0], _q[:, 1]))


def _hermite():
    """Weights that change node values into the values at the fine places: a smooth curve through the nodes."""
    w = np.zeros((len(_fine), 10))
    for k, t in enumerate(_fine):
        i = min(int(t), 8)
        u = t - i
        for node, f in ((i, 2 * u**3 - 3 * u**2 + 1), (i + 1, -2 * u**3 + 3 * u**2)):
            w[k, node] += f
        for node, f in ((i, u**3 - 2 * u**2 + u), (i + 1, u**3 - u**2)):
            a, b = max(node - 1, 0), min(node + 1, 9)
            w[k, b] += f / (b - a)
            w[k, a] -= f / (b - a)
    return w


_weights = _hermite()
# At the middle, the curve is symmetrical: no slope there
_cache = {}


def cut(z):
    """x and y at the fine places of the horizontal cut at z."""
    key = round(z, 7)
    if key not in _cache:
        k = smooth(1.60, 3.45, z)
        nodes = _low + (_high - _low) * k
        yc = middle(z)
        nodes[2, 0], nodes[3, 0] = _edges(z)
        nodes[1, 0] = nodes[2, 0] * 0.56
        # The curve must end before the joint with the wall.
        far = min(nodes[9, 1], SEAM - 0.12 - yc)
        nodes[5:, 1] = nodes[4, 1] + (nodes[5:, 1] - nodes[4, 1]) * (far - nodes[4, 1]) / (nodes[9, 1] - nodes[4, 1])
        x, y = _weights @ nodes[:, 0], _weights @ nodes[:, 1]
        u = np.clip(_fine / 1.0, 0, 1)
        y = np.where(_fine < 1, nodes[1, 1] * u * u, y) if nodes[1, 1] else y
        _cache[key] = np.maximum.accumulate(x + _fine * 1e-7) * width(z) / SIDE, np.maximum.accumulate(y + _fine * 1e-7) + yc
    return _cache[key]


def at(t, z):
    """The point of the surface at the node t and the height z."""
    x, y = cut(z)
    return V(np.interp(t, _fine, x), np.interp(t, _fine, y), z)


def front(x, z):
    """The surface seen from the front."""
    a, b = cut(z)
    return V(x, np.interp(abs(x), a, b), z)


def cheek(y, z):
    """The surface seen from the side, x > 0."""
    a, b = cut(z)
    return V(np.interp(y, b, a), y, z)


def slope(t, z):
    """The direction to the outside."""
    a, b = (max(t - 0.02, 0), t + 0.02), (z - 2e-3, z + 2e-3)
    n = unit(np.cross(at(a[1], z) - at(a[0], z), at(t, b[1]) - at(t, b[0])))
    return n


# The way up the profile in the middle, for the texture
_way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_q, axis=0), axis=1))])


def up(z):
    return float(np.interp(z, _q[:, 0], _way))


# ---- Places on it. [3]
SCREEN = 1.873, 3.51  # the windscreen: lower and upper edge
OPENING = 0.694, 1.371, 1.400  # of the coupler: half of the width, and its upper edge in the middle and at the corner
LOWEST, LIP = 0.56, 0.62  # the lower edge, and the lower edge of the opening
STRIP_T, CORNER_T = [2, 2.33, 2.67, 3], [3, 3.25, 3.5, 3.75, 4, 4.5]  # the nets beside the windscreen
LOW_T = [0, 0.5, 1, 1.5, *STRIP_T, *CORNER_T[1:], 5, 6, 7, 8]
TOP_T = [*LOW_T, 9]
# y, z of the black panel with the side window
WINDOW = [(-11.215, 3.065), (-11.295, 3.040), (-11.43, 2.985), (-11.585, 2.885), (-11.770, 2.645), (-11.955, 2.355), (-12.18, 1.985), (-12.41, 1.600), (-11.24, 1.729)]


def border(t, z0, z1, step=0.09):
    """Heights along the edge at the node t."""
    return [float(z) for z in np.linspace(z0, z1, max(2, math.ceil((z1 - z0) / step) + 1))]


def build(m):
    """x > 0. Skin, windscreen, side window and dome. The caller adds the mirror image."""
    roof = section(EDGE)[1]
    (low, high), (w, zm, zc) = SCREEN, OPENING
    # Beside the windscreen, the surface bends much. There, a regular net follows it better than triangles of any shape.
    zs = sorted({*border(0, LOWEST, low), *border(0, low, high), roof, (high + roof) / 2})
    for band, isl in ((STRIP_T, "front"), (CORNER_T, "cheek")):
        P = np.array([[at(t, z) for z in zs] for t in band])
        N = np.array([[slope(t, z) for z in zs] for t in band])
        m.grid(P, "paint", isl=isl, normals=N)
    inner, outer = [at(GLASS_EDGE, z) for z in zs], [at(CORNER_T[-1], z) for z in zs]
    pillar = [p for p, z in zip(inner, zs) if low - 1e-6 <= z <= high + 1e-6]
    # The skin around the windscreen: the opening for the coupler is a notch
    line = [(0, zm), (w * 0.5, zm + 0.006), (w - 0.03, zc), (w, zc - 0.03), (w, LIP + 0.06), (w - 0.06, LIP), (0, LIP), (0, LOWEST), *[(at(t, LOWEST)[0], LOWEST) for t in LOW_T[1:] if t < GLASS_EDGE]]
    line += [(p[0], p[2]) for p in inner if p[2] <= low + 1e-6] + [(x, low) for x in np.linspace(pillar[0][0], 0, 9)[1:]]
    m.surface(front, line, "paint", step=(0.13, 0.10), isl="front")
    line = [(x, high) for x in np.linspace(0, pillar[-1][0], 11)] + [(p[0], p[2]) for p in inner if p[2] > high + 1e-6] + [(at(t, roof)[0], roof) for t in TOP_T[::-1] if t < GLASS_EDGE]
    m.surface(front, line, "paint", step=(0.13, 0.10), isl="front")
    # The cheek with its window
    line = [(p[1], p[2]) for p in outer[:-1]] + [(at(t, roof)[1], roof) for t in TOP_T if t >= CORNER_T[-1]]
    line += [(SEAM, roof), (SEAM, 2.9), (SEAM, 1.9), (SEAM, 0.93), (-11.20, 0.93), (-11.30, LOWEST), *[(at(t, LOWEST)[1], LOWEST) for t in LOW_T[::-1] if CORNER_T[-1] < t < 9]]
    hole = rounded(WINDOW, [0.0, 0.02, 0.1, 0.1, 0.1, 0.1, 0.1, 0.03, 0.02], 2)
    m.surface(cheek, line, "paint", holes=[hole], step=(0.22, 0.14), isl="cheek")
    # The dome: from the roof edge up to the middle
    P = np.array([[*(at(t, section(s)[1]) for t in TOP_T), wall_at(SEAM, s)] for s in ROOF_STEPS[:-1]] + [[V(0, y, TOP) for y in np.linspace(middle(3.888), SEAM, len(TOP_T) + 1)]])
    m.grid(P, "paint", isl="dome", flip=True)
    windscreen(m, pillar, low, high)
    side_window(m, hole)
    # The lower edge is bent to the inside
    a = [at(t, LOWEST) for t in LOW_T] + [cheek(-11.30, LOWEST)]
    P = []
    for d, h in ((0.0, 0.0), (0.02, 0.045), (0.08, 0.075)):
        P.append([V(p[0] * (1 - d / 1.3), p[1] + d * max(0.0, 1 - i / 9), LOWEST - h) for i, p in enumerate(a)])
    m.grid(np.array(P), "paint", isl="gray")


def wall_at(y, s):
    x, z = section(s)
    return V(x, y, z)


CLEAR = [(0.0, 2.235), (0.765, 2.235), (0.945, 3.215), (0.0, 3.235)]  # the part of the windscreen without the black edge: x, z


def windscreen(m, pillar, low, high):
    n = 9
    outline = [(x, low) for x in np.linspace(0, pillar[0][0], n)] + [(p[0], p[2]) for p in pillar[1:-1]] + [(x, high) for x in np.linspace(pillar[-1][0], 0, 11)]
    clear = rounded(CLEAR, [0, 0.10, 0.10, 0], 3)
    skin = offset(front, -0.005)
    m.surface(skin, outline + [(0, clear[-1][1])] + clear[::-1][1:-1] + [(0, clear[0][1])], "black", step=(0.13, 0.12))
    m.surface(skin, clear, "windscreen", step=(0.16, 0.16))
    # The edge between skin and glass: a dark joint
    p = np.array([front(a, b) for a, b in outline])
    for a, b in zip(range(n - 1, len(p) - 1), range(n, len(p))):
        n_ = V(0, -0.8, 0.6) * 0.006
        m.add([p[a], p[a] - n_, p[b] - n_, p[b]], "rubber")


def side_window(m, hole):
    """Black glass. Only the field for the driver is clear."""
    skin = offset(cheek, -0.004)
    view = rounded([(-11.27, 2.10), (-11.27, 2.97), (-11.43, 2.91), (-11.56, 2.82), (-11.70, 2.62), (-11.76, 2.53), (-11.76, 2.10)], [0.05, 0.03, 0.05, 0.05, 0.05, 0.03, 0.05], 2)
    nose = rounded([(-11.82, 2.10), (-11.82, 2.43), (-12.00, 2.15), (-12.03, 2.10)], [0.03, 0.03, 0.03, 0.02], 1)
    m.surface(skin, hole, "black", holes=[view, nose], step=(0.2, 0.2))
    for v in (view, nose):
        m.surface(offset(cheek, -0.008), v, "windscreen" if v is view else "glass", step=(0.2, 0.2))
        m.surface(offset(cheek, -0.001), inset(v, -0.022), "rubber", holes=[v], step=(0.2, 0.2))
