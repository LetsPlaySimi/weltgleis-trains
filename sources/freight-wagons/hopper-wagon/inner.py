"""The steel inside the hopper: rust, and bright streaks where the load slides over it. Every livery gets the same one."""
import numpy as np
from textures import clouds
import wagon

RUST, DARK, BRIGHT = np.array([0.40, 0.245, 0.165]), np.array([0.235, 0.165, 0.130]), np.array([0.56, 0.545, 0.525])
STEPS = 20  # shades of each mixture; fewer make the PNG much smaller


def steel(name):
    """Colour (sRGB) and how bare the metal is, for the pixels of a region, rows from the top."""
    r = wagon.LAYOUT.regions[name]
    u, v = np.meshgrid(r.u0 + (np.arange(r.w) + 0.5) / r.scale, r.v1 - (np.arange(r.h) + 0.5) / r.scale)
    seed = list(wagon.LAYOUT.regions).index(name) * 7
    at = lambda a, b: np.stack([u * a, v * b, np.zeros_like(u)], -1)
    spots, streaks, wide = clouds(at(1, 1), 3.5, seed), clouds(at(9, 0.8), 1.0, seed + 3), clouds(at(1, 0.7), 1.1, seed + 5)
    # The saddle is scraped most, the walls more below than at their top
    worn = 0.62 if name == "saddle" else np.clip(0.66 - 0.16 * (v - 1.0), 0.16, 0.60)
    bare = np.clip((streaks * 0.65 + wide * 0.55 - 0.90 + worn * 0.62) * 3.2, 0, 1)
    step = lambda x: np.round(np.clip(x, 0, 1) * STEPS) / STEPS
    bare, dark = step(bare * 0.9), step((spots - 0.35) * 2.2)
    c = RUST + (DARK - RUST) * dark[..., None] * 0.8
    return c + (BRIGHT - c) * bare[..., None], bare


def paint(p):
    for name in wagon.INSIDE:
        r = wagon.LAYOUT.regions[name]
        p.image[r.y:r.y + r.h, r.x:r.x + r.w] = steel(name)[0]


def finish(orm):
    """For build.py: rough rust and smoother metal in the picture of shadows, roughness and metal (rows from the bottom)."""
    k = wagon.LAYOUT.size // orm.shape[0]
    flat = orm[::-1]
    for name in wagon.INSIDE:
        r = wagon.LAYOUT.regions[name]
        bare = steel(name)[1][::k, ::k]
        part = flat[r.y // k:r.y // k + bare.shape[0], r.x // k:r.x // k + bare.shape[1]]
        part[..., 1], part[..., 2] = 0.86 - 0.34 * bare, 0.75 * bare
    return orm
