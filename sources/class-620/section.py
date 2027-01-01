"""The cross-section. `s` is the height where the wall is vertical. Above that, it is the way along the wall to the middle of the roof."""
import numpy as np
from measures import *
from shapes import *

# [2], [3] x, z
_line = spline([(SIDE, BEND), (1.368, 3.16), (1.300, 3.374), (1.193, 3.640), (1.150, 3.692), (1.064, 3.725), (0.774, 3.820), (0.483, 3.865), (0.19, 3.886), (0.0, TOP)])
_t = np.linspace(0, 1, 800)
_p = np.array([_line(t) for t in _t])
_l = BEND + np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_p, axis=0), axis=1))])
MID = float(_l[-1])


def section(s):
    """x and z of the wall at s."""
    if s <= BEND:
        return SIDE, s
    x, z = _line(np.interp(s, _l, _t))
    return float(x), float(z)


def s_of(z):
    return z if z <= BEND else float(np.interp(z, _p[:, 1], _l))


def s_of_x(x):
    return float(np.interp(-abs(x), -_p[:, 0], _l))


EDGE = s_of(3.640)  # the joint between wall and roof
ROOF_STEPS = [s_of(z) for z in (3.640, 3.692, 3.725, 3.775, 3.820, 3.848, 3.868, 3.881)] + [MID]


def wall(y, s):
    x, z = section(s)
    return V(x, y, z)


def offset(f, d):
    """The same surface, moved to the outside by d."""
    e = 1e-4

    def g(a, b):
        n = np.cross(f(a + e, b) - f(a - e, b), f(a, b + e) - f(a, b - e))
        return f(a, b) + unit(n) * d

    return g


def arch(low, top, d):
    """x and z of the edge of a wall across the car, for x > 0. The edge is d inside the skin and it bends with the skin."""
    f = offset(wall, -d)
    return [(SIDE - d, low), *((float(p[0]), float(p[2])) for p in (f(0.0, s) for s in np.linspace(BEND, s_of(top), 4)))]
