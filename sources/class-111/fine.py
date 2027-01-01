"""Fine textures that repeat, for the cab. Each gives how light it is (1 is the plain colour), how rough, how metallic, and its normal map."""
import math
import numpy as np
from sheet import grain


def _tilt(slope_x, slope_y):
    n = np.stack([-slope_x, -slope_y, np.ones_like(slope_x)], 2)
    return n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5


def _slopes(h, pixel):
    """How steep a height in metres is, with the first row below."""
    return (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * pixel), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * pixel)


def _bumps(shape, wave, seed, steep):
    """Bumps whose sides have this slope."""
    x, y = _slopes(grain(shape, wave, seed), 1)
    k = steep / x.std()
    return x * k, y * k


def _add(*slopes):
    return sum(s[0] for s in slopes), sum(s[1] for s in slopes)


def _scratches(n, count, seed, length=(0.05, 0.3), wide=0.7):
    """Fine lines in all directions, across the edges to the other side."""
    r, out = np.random.default_rng(seed), np.zeros((n, n), np.float32)
    for _ in range(count):
        x, y, a, l, deep = r.random() * n, r.random() * n, r.random() * 6.28, r.uniform(*length) * n, r.uniform(0.25, 1)
        t = np.arange(0, l, 0.5)
        bend = r.normal() * 0.15 * t * t / l
        px, py = x + math.cos(a) * t - math.sin(a) * bend, y + math.sin(a) * t + math.cos(a) * bend
        np.maximum.at(out, (py.astype(int) % n, px.astype(int) % n), (deep * np.sin(np.pi * t / l) ** 0.5).astype(np.float32))
    return out


def moulded(n=1024):
    """Plastic from a mould: a fine grain, slightly uneven, wiped, with a few scratches."""
    s = (n, n)
    wiped, lines = np.clip(grain(s, 190, 1) * 0.6 + grain(s, 60, 2) * 0.4, -2, 2), _scratches(n, 46, 3)
    tone = 1 + 0.014 * grain(s, 5, 4) + 0.008 * wiped - 0.05 * lines
    rough = 0.46 + 0.040 * wiped + 0.02 * grain(s, 5, 5) + 0.12 * lines
    return tone, rough, None, _tilt(*_add(_bumps(s, 4.5, 6, 0.034), _bumps(s, 34, 7, 0.006)))


def flakes(n=512):
    """Silvery paint on sheet: tiny flakes that shine."""
    s = (n, n)
    f, wiped = grain(s, 2.6, 11), grain(s, 90, 12)
    tone = 1 + 0.10 * np.clip(f, -1.5, 2.5) + 0.02 * wiped
    return tone, 0.42 + 0.05 * wiped - 0.05 * f, np.clip(0.35 + 0.15 * f, 0, 0.8), _tilt(*_add(_bumps(s, 3, 13, 0.05), _bumps(s, 40, 14, 0.010)))


def speckled(n=1024):
    """The floor: rubber with light and dark specks, with the dust of shoes."""
    s = (n, n)
    a, b, dust = grain(s, 5, 21), grain(s, 7, 22), np.clip(grain(s, 150, 23) * 0.6 + grain(s, 30, 24) * 0.4, -2, 2)
    tone = 1 + 0.9 * np.clip((a - 1.5) / 0.3, 0, 1) - 0.45 * np.clip((b - 1.4) / 0.3, 0, 1) + 0.10 * np.clip(dust, 0, 2) + 0.04 * grain(s, 3, 25)
    return tone, 0.58 + 0.07 * dust, None, _tilt(*_bumps(s, 7, 26, 0.09))


def drops(n=1024):
    """Plate with raised drops in pairs, each pair across the next. Between them is dirt, and shoes have polished their tops."""
    cells, metre = 8, 0.24
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * cells
    h = np.zeros((n, n))
    size = metre / cells
    for i in range(-1, cells + 1):
        for j in range(-1, cells + 1):
            u, v = (x - i - 0.5) * size, (y - j - 0.5) * size
            near = (abs(u) < size) & (abs(v) < size)
            u, v = u[near], v[near]
            if (i + j) % 2:
                u, v = -v, u
            for side in (-0.0046, 0.0046):
                # A drop is pointed at both ends and a little bent.
                w = v - side - 0.0010 * np.cos(u / 0.012 * math.pi / 2)
                q = 1 - (u / 0.0145) ** 2 - (w / 0.0030) ** 2
                h[near] = np.maximum(h[near], np.clip(q * 1.5, 0, 1) ** 0.6)
    s = (n, n)
    big, fine, lines = grain(s, 170, 31), grain(s, 4, 32), _scratches(n, 260, 33, (0.02, 0.12))
    dirt = np.clip((1 - h) * (0.30 + 0.16 * big) + 0.05 * fine, 0, 0.75)
    edge = np.clip(1 - np.abs(h - 0.25) / 0.25, 0, 1)
    tone = (1 - dirt) * (0.86 + 0.14 * h) * (1 - 0.35 * edge) + 0.10 * lines
    rough = 0.40 + 0.35 * dirt - 0.12 * h + 0.03 * fine
    metal = np.clip(1 - 0.7 * dirt, 0, 1)
    return tone, rough, metal, _tilt(*_add(_slopes(h * 0.0013, metre / n), _bumps(s, 3.5, 34, 0.03)))


def ribs(n=512):
    """Cloth of the seats: ribs lengthwise, woven across, rubbed and faded in places."""
    s = (n, n)
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
    wave = 0.5 + 0.5 * np.cos(2 * math.pi * 32 * x + 0.35 * grain(s, 40, 41))
    yarn = 0.5 + 0.5 * np.cos(2 * math.pi * 86 * y + math.pi * np.floor(64 * x))
    fuzz, worn = grain(s, 2.8, 42), grain(s, 110, 43)
    h = 0.0006 * np.sqrt(wave) + 0.00016 * yarn * wave + 0.00004 * fuzz
    tone = (0.50 + 0.55 * wave) * (0.86 + 0.20 * yarn) * (1 + 0.10 * fuzz + 0.08 * worn)
    a, b = _slopes(h, 0.10 / n)
    return tone, 0.93 + 0.03 * fuzz, None, _tilt(a * 0.55, b * 0.55)


def holes(n=256):
    """Sheet with small holes, for the air."""
    y, x = ((np.mgrid[0:n, 0:n] + 0.5) / n * 12) % 1 - 0.5
    r = np.hypot(x, y) * 0.008
    open_ = np.clip((0.0022 - r) / 0.0003, 0, 1)
    return 1 - 0.96 * open_, 0.5 + 0.4 * open_, None, _tilt(*_slopes(-0.0002 * open_, 0.096 / n))


def squares(n=1024):
    """The cloth of the seats: dark blue, woven, with small squares and dashes in red, green and light blue scattered over it."""
    s, r = (n, n), np.random.default_rng(45)
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
    yarn = 0.5 + 0.25 * np.cos(2 * math.pi * 128 * x) + 0.25 * np.cos(2 * math.pi * 128 * y + math.pi * np.floor(256 * x))
    fuzz, worn = grain(s, 2.6, 46), grain(s, 170, 47)
    colour = np.ones((n, n, 3)) * np.array([0.022, 0.024, 0.115])
    cells = 16
    for i in range(cells):
        for j in range(cells):
            kind = r.integers(0, 6)
            c = np.array([(0.34, 0.05, 0.10), (0.06, 0.30, 0.24), (0.12, 0.26, 0.62), (0.30, 0.12, 0.42), (0.06, 0.30, 0.24), (0.10, 0.11, 0.38)][kind])
            w, h = ((0.011, 0.011), (0.015, 0.007), (0.007, 0.013))[r.integers(0, 3)]
            cx, cy = (i + 0.5 + r.uniform(-0.25, 0.25)) / cells, (j + 0.5 + r.uniform(-0.25, 0.25)) / cells
            inside = np.clip((w - abs((x - cx + 0.5) % 1 - 0.5)) * n / 2 + 0.5, 0, 1) * np.clip((h - abs((y - cy + 0.5) % 1 - 0.5)) * n / 2 + 0.5, 0, 1)
            colour += (c - colour) * (inside * 0.9)[..., None]
    tone = colour * ((0.72 + 0.42 * yarn) * (1 + 0.10 * fuzz + 0.06 * worn))[..., None]
    a, b = _slopes(0.00016 * yarn + 0.00003 * fuzz, 0.24 / n)
    return tone, 0.93 + 0.03 * fuzz, None, _tilt(a * 0.6, b * 0.6)


FINE = {"moulded": moulded, "flakes": flakes, "speckled": speckled, "drops": drops, "ribs": ribs, "holes": holes, "squares": squares}
