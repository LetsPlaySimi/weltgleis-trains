"""What is in the wagon: heaps with the cones that loading leaves, and a picture of their lumps that repeats.

Bulk densities are estimates: iron ore in pieces 2.4 t/m3, hard coal 0.85 t/m3. The ore has the volume of 66 t, so that the wagon weighs
90 t; it ends far below the edge. The coal weighs what 75 m3 [1] would; the hopper of the model holds 63 m3 up to its edge, so its saddle
is probably higher or its sheets are thicker than on the real wagon.
"""
import numpy as np
from textures import noise
import wagon

ORE, COAL = 2.4, 0.85
TILE = 1.6  # metres for one repetition of the picture
kind = "ore"
# Cones in each half of the wagon: how far from the middle, to the side, how high above the lowest level
ORE_CONES = [[(1.45, 0.10, 0.86), (3.75, -0.14, 0.98)], [(1.20, -0.12, 0.95), (3.55, 0.08, 0.80)]]
COAL_CONES = [[(0.95, 0.05, 0.62), (2.55, -0.10, 0.70), (4.25, 0.06, 0.64)], [(1.10, -0.08, 0.68), (2.75, 0.08, 0.60), (4.30, -0.04, 0.70)]]


def height(x, y, cones, half, slope):
    """Above the lowest level; y is the distance from the middle of the wagon."""
    h = np.stack([top - slope * (np.sqrt((x - b) ** 2 + (y - a) ** 2 + 0.05) - 0.22) for a, b, top in cones])
    h = np.log(np.exp(h * 9).sum(0)) / 9  # the highest one, with soft valleys
    p = np.stack([x, y, np.full_like(x, half * 9.0)], -1)
    return h + 0.10 * (noise(p, 1.7, 3) - 0.5) + 0.05 * (noise(p, 5.0, 8) - 0.5)


def near(z):
    """Where the saddle and the wall across are at this height."""
    w, z0, z1 = wagon.CROSS
    return np.interp(z, (z0, 2.877, z1), (w, w * 0.72, 0.012))


def surface(level, cones, half, slope, nx, ny):
    """Points from wall to wall. The walls lean, so how wide the heap is depends on its height there."""
    s, t = np.meshgrid(np.linspace(-1, 1, nx + 1), np.linspace(0, 1, ny + 1), indexing="ij")
    z = np.full(s.shape, level + 0.3)
    for _ in range(40):
        zc = np.clip(z, 1.0, 4.0)
        a, b = near(zc) - 0.02, wagon.inner_end(zc) + 0.02
        x, y = s * (wagon.inner_width(zc) + 0.02), a + (b - a) * t
        z = 0.5 * z + 0.5 * (level + height(x, y, cones, half, slope))
    return np.stack([x, y, z], -1)


def volume(level, cones, half, slope):
    """Between the heap and the saddle, in thin columns; what is under walls that lean inwards is cut off where they are."""
    d = 0.04
    x, y = np.meshgrid(np.arange(-1.52, 1.53, d), np.arange(0, 5.7, d), indexing="ij")
    top, v = level + height(x, y, cones, half, slope), 0.0
    for z in np.arange(1.0, 4.6, d) + d / 2:
        floor = wagon.RIDGE - (wagon.RIDGE - wagon.FOOT[1]) / wagon.FOOT[0] * np.abs(x)
        q = min(z, 4.0)
        v += ((z < top) & (z > floor) & (np.abs(x) < wagon.inner_width(q)) & (y > near(q)) & (y < wagon.inner_end(q))).sum() * d ** 3
    return v


def add(m, cones, slope, level, nx, ny):
    for half, c in enumerate(cones):
        P = surface(level[half], c, half, slope, nx, ny)
        if half:
            P = P * (-1, -1, 1)
        uv = P[..., :2] / TILE
        m.grid(P, "load", uv=uv)


def ore(m):
    global kind
    kind = "ore"
    want, levels = 66.0 / ORE / 2, []
    for half, c in enumerate(ORE_CONES):
        lo, hi = 1.2, 3.2
        for _ in range(12):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if volume(mid, c, half, 0.62) < want else (lo, mid)
        levels.append((lo + hi) / 2)
    print("ORE", round(66.0 / ORE, 1), "m3, lowest level", [round(x, 2) for x in levels])
    add(m, ORE_CONES, 0.62, levels, 14, 26)


def coal(m):
    global kind
    kind = "coal"
    levels = [3.62, 3.62]
    v = sum(volume(l, c, i, 0.52) for i, (l, c) in enumerate(zip(levels, COAL_CONES)))
    print("COAL", round(v, 1), "m3,", round(v * COAL, 1), "t")
    add(m, COAL_CONES, 0.52, levels, 14, 28)


def lumps(n, size, seed):
    """Stones on a picture that repeats: height of each as a cut gem from 0 to 1, and a number for each."""
    g = np.random.default_rng(seed)
    at, tilt, own = g.random((n, n, 2)) * 0.9, g.normal(0, 0.55, (n, n, 2)), g.random((n, n))
    top = 0.6 + 0.4 * g.random((n, n))
    c = (np.arange(size) + 0.5) / size * n
    x, y = np.meshgrid(c, c)
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    best, name = np.full(x.shape, -9.0), np.zeros(x.shape)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            p, q = (i + a) % n, (j + b) % n
            dx, dy = x - (i + a) - at[q, p, 0], y - (j + b) - at[q, p, 1]
            # Corners instead of a ball: the largest of some slopes
            far = np.maximum(np.maximum(np.abs(dx * 0.95 + dy * 0.3), np.abs(dy * 0.95 - dx * 0.3)), np.abs(dx + dy) * 0.72)
            h = top[q, p] * (1.25 - 1.55 * far) + tilt[q, p, 0] * dx * 0.7 + tilt[q, p, 1] * dy * 0.7
            h = np.minimum(h, top[q, p] * 0.85 + tilt[q, p, 0] * dx * 0.5 + tilt[q, p, 1] * dy * 0.5)
            name = np.where(h > best, own[q, p], name)
            best = np.maximum(best, h)
    return best, name


def load():
    """Colour (linear), roughness and normal map of the material `load`, rows from the bottom."""
    size = 1024
    coal = kind == "coal"
    # Lumps for one repetition of 1.6 m, and how high they are in metres
    sizes = ((20, 0.050), (44, 0.024), (100, 0.011)) if coal else ((26, 0.034), (56, 0.019), (120, 0.009))
    h, tone = np.full((size, size), -1.0), np.zeros((size, size))
    for k, (n, high) in enumerate(sizes):
        a, name = lumps(n, size, 11 * k + coal)
        if k == 0:  # the large ones lie apart
            a = np.where(name > (0.45 if coal else 0.62), a, -1)
        a = a * high + (0.004 if k == 1 else 0.0)
        tone, h = np.where(a > h, name, tone), np.maximum(h, a)
    deep = np.clip((h - np.percentile(h, 4)) / (np.percentile(h, 85) - np.percentile(h, 4)), 0, 1)
    if coal:
        colour = np.array([0.021, 0.021, 0.023]) * (0.55 + 1.15 * tone[..., None]) * (0.35 + 0.65 * deep[..., None])
        rough = 0.74 - 0.30 * tone * deep
    else:
        red, grey = np.array([0.130, 0.040, 0.022]), np.array([0.085, 0.048, 0.038])
        colour = (red + (grey - red) * np.clip(tone * 2 - 1, 0, 1)[..., None]) * (0.55 + 0.75 * tone[..., None]) * (0.40 + 0.60 * deep[..., None])
        rough = 0.92 - 0.12 * tone
    gy, gx = [(np.roll(h, -1, a) - np.roll(h, 1, a)) / 2 * size / TILE for a in (0, 1)]
    n = np.stack([-gx, -gy, np.ones_like(h)], 2)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return colour, rough, n * 0.5 + 0.5
