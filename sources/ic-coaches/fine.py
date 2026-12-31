"""Fine textures that repeat, for the surfaces of the cab: how light, how rough, how metallic, and the normal map."""
import math
import numpy as np
from sheet import grain


def _normals(slope_x, slope_y):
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
    return tone, rough, None, _normals(*_add(_bumps(s, 4.5, 6, 0.034), _bumps(s, 34, 7, 0.006)))


def grooves(n=512):
    """Rolled metal with grooves across, for the place of the feet. One tile has 8 of them."""
    s = (n, n)
    y = (np.mgrid[0:n, 0:n][0] + 0.5) / n * 8 % 1
    h = np.clip(np.minimum(y - 0.12, 0.88 - y) / 0.16, 0, 1)
    dirt = np.clip((1 - h) * 0.5 + 0.08 * grain(s, 60, 31), 0, 0.8)
    return (1 - dirt) * (0.92 + 0.05 * grain(s, 4, 32)), 0.42 + 0.35 * dirt, np.clip(1 - 0.8 * dirt, 0, 1), _normals(*_add(_slopes(h * 0.0022, 0.12 / n), _bumps(s, 3.5, 34, 0.03)))


def carpet(n=1024):
    """Carpet with ribs across, dark with lighter threads."""
    s = (n, n)
    y = (np.mgrid[0:n, 0:n][0] + 0.5) / n * 48
    rib = 0.5 + 0.5 * np.cos(2 * math.pi * y + 0.5 * grain(s, 24, 21))
    fuzz, thread, worn = grain(s, 3, 22), grain(s, 4, 23), grain(s, 180, 24)
    tone = (0.45 + 0.65 * rib) * (1 + 0.20 * fuzz) + 1.6 * np.clip((thread - 1.9) / 0.4, 0, 1) + 0.08 * worn
    a, b = _slopes(0.0011 * rib + 0.00012 * fuzz, 0.4 / n)
    return np.clip(tone, 0.05, None), np.full(s, 0.95), None, _normals(a * 0.6, b * 0.6)


def dots(n=1024):
    """Cloth of the seats: dark blue with small light squares strewn over it. Three colours instead of one."""
    s = (n, n)
    y, x = np.mgrid[0:n, 0:n]
    weave = 0.5 + 0.5 * np.cos(2 * math.pi * x * 96 / n) * np.cos(2 * math.pi * y * 96 / n)
    fuzz, worn = grain(s, 3, 42), grain(s, 160, 43)
    tone = np.repeat(((0.75 + 0.45 * weave) * (1 + 0.10 * fuzz + 0.05 * worn))[..., None], 3, 2)
    r = np.random.default_rng(7)
    cell = n // 32
    for i in range(32):
        for j in range(32):
            if (i + j) % 2:
                continue
            a, b = i * cell + int(r.integers(4, cell - 12)), j * cell + int(r.integers(4, cell - 12))
            light = ((7.0, 6.0, 3.2), (3.0, 3.4, 3.0), (1.6, 3.4, 2.6))[int(r.integers(0, 3))]
            tone[a:a + 7, b:b + 7] = np.array(light) * (0.8 + 0.25 * weave[a:a + 7, b:b + 7, None])
    a, b = _slopes(0.0002 * weave + 0.00005 * fuzz, 0.24 / n)
    return tone, 0.93 + 0.03 * fuzz, None, _normals(a * 0.6, b * 0.6)


FINE = {"moulded": moulded, "grooves": grooves, "carpet": carpet, "dots": dots}
