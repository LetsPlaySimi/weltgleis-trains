"""What hangs below the floor for the brake. Sizes and places are estimates after photos of wagons with the brake KE-GP."""
from ends import *


def tank(m, a, b, r=0.17, tint=CAST):
    """An air reservoir with round ends from a to b."""
    a, b = V(*a), V(*b)
    h = np.linalg.norm(b - a)
    m.lathe([(0, 0), (r * 0.6, 0.02), (r * 0.9, 0.06), (r, 0.11), (r, h - 0.11), (r * 0.9, h - 0.06), (r * 0.6, h - 0.02), (0, h)], U, a, b - a, 12, 50, tint=tint)


def cylinder(m, at, tint=CAST, along=1):
    """The brake cylinder, 1 m with its rod, along Y."""
    x, y, z = at
    m.lathe([(0, 0), (0.15, 0), (0.18, 0.04), (0.18, 0.38), (0.21, 0.385), (0.21, 0.42), (0.10, 0.47), (0.04, 0.50), (0.03, 0.95), (0, 0.95)], U, (x, y, z), (0, along, 0), 14, 40, tint=tint)


def valve(m, at, tint=CAST):
    """The distributor valve with its flanges, about 0.45 m wide."""
    x, y, z = at
    m.box((x - 0.10, y - 0.14, z - 0.16), (x + 0.10, y + 0.14, z + 0.12), U, tint=tint)
    m.cyl((x, y, z - 0.30), (x, y, z - 0.16), 0.085, U, 10, tint=tint)
    m.cyl((x, y - 0.23, z), (x, y + 0.23, z), 0.065, U, 10, tint=tint)


def changeover(m, s, y, x=1.20, z=0.80, tint=CAST):
    """The lever for G and P at a side with its plate, and the release of the brake below it. `paint` shows nothing here: draw the letters beside it."""
    m.box((s * (x - 0.02), y - 0.16, z - 0.10), (s * x, y + 0.16, z + 0.10), U, tint=tint)
    m.cyl((s * x, y, z), (s * (x + 0.03), y, z), 0.03, U, 8, tint=STEEL)
    m.box((s * (x + 0.022), y - 0.012, z), (s * (x + 0.036), y + 0.10, z + 0.022), U, tint=YELLOW)
    rail(m, [(s * (x - 0.02), y + 0.26, z + 0.06), (s * (x + 0.02), y + 0.26, z - 0.05), (s * (x + 0.02), y + 0.38, z - 0.05), (s * (x - 0.02), y + 0.38, z + 0.06)], 0.008, STEEL, 0.03)


def pipe(m, length, x=0.30, z=0.80):
    """The brake pipe from end to end."""
    m.cyl((x, -length / 2 + 0.7, z), (x, length / 2 - 0.7, z), 0.022, U, 6, caps=False, tint=CAST)


def equipment(m, length, z=0.72, y=0.0):
    """A whole set in the middle of a wagon, with its highest parts at z + 0.25."""
    tank(m, (-0.55, y - 1.35, z), (-0.55, y - 0.15, z))
    tank(m, (0.62, y + 0.55, z), (0.62, y + 1.15, z), 0.14)
    cylinder(m, (0.05, y - 1.2, z))
    valve(m, (0.60, y - 0.25, z))
    m.cyl((0.05, y - 0.25, z), (0.05, y + 1.6, z), 0.02, U, 6, tint=CAST)
    pipe(m, length, z=z + 0.14)
    for s in (-1, 1):
        changeover(m, s, y - s * 0.9)


def handwheel(m, s, y, x=1.28, z=1.10, r=0.22, tint=YELLOW):
    """The wheel of the parking brake at the side."""
    c = V(s * x, y, z)
    m.tube([c + V(0, r * math.cos(t), r * math.sin(t)) for t in np.arange(16) * math.pi / 8], 0.013, U, 5, closed=True, tint=tint)
    for t in (0.5, 2.6, 4.7):
        m.cyl(c, c + V(0, r * math.cos(t), r * math.sin(t)), 0.010, U, 5, caps=False, tint=tint)
    m.cyl(c - V(s * 0.10, 0, 0), c + V(s * 0.015, 0, 0), 0.03, U, 8, tint=tint)
