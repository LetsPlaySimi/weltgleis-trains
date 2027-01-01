"""Equipment on the roof. Places from the drawing [2] and the photos [3], see measures.py."""
import math
import numpy as np
from measures import *
from section import s_of_x, section
from shapes import *
from shell import ALU, BLACK, DARK, GREY, LIGHT, STEEL, U

TUBE = (0.055, 0.057, 0.060)
COVER, RAIL = (0.20, 0.215, 0.23, 0.15), (0.10, 0.10, 0.10, 0.5)

# For each car: coolers (y0, y1), exhausts, flat vents, small boxes. Car B is seen from the left in the drawing, car A from the right.
EQUIPMENT = {
    "a": {"coolers": [(-8.37, -5.73), (5.60, 8.23)], "exhausts": [-5.32], "vents": [-9.14, -4.53, -2.82, -0.75, 0.66, 2.74, 4.10, 9.00, 10.38, 11.77], "boxes": [-3.93, 4.82], "antenna": -9.14},
    "b": {"coolers": [(-8.41, -5.78), (5.78, 8.35)], "exhausts": [-5.32, 5.28], "vents": [-9.15, -4.60, -2.82, -0.76, 0.62, 2.72, 9.00, 10.40, 11.75], "boxes": [-4.00, 3.90], "antenna": -9.15},
    "c": {"coolers": [(-8.27, -5.62), (5.79, 8.39)], "exhausts": [5.29], "vents": [-11.80, -10.44, -9.05, -4.13, -2.76, -0.67, 0.70, 2.77, 4.49, 9.12], "boxes": [-4.82, 3.92], "antenna": None},
}


def height(x):
    return section(s_of_x(x))[1]


def cooler(m, y0, y1):
    """Air conditioning: a flat box with fans in the middle, a long round cover along each edge, and rails at the ends."""
    m.box((-0.50, y0 + 0.10, 3.84), (0.50, y1 - 0.10, 3.965), U, 0.02, tint=GREY)
    n = 3
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        m.lathe([(0.30, 0), (0.30, 0.035), (0.265, 0.040), (0.255, 0.010), (0.07, 0.006), (0.07, 0.020), (0, 0.022)], U, (0, y, 3.965), (0, 0, 1), 20, 30, tint=TUBE)
        for k in range(4):
            a = math.pi * k / 4
            d = V(math.cos(a), math.sin(a), 0) * 0.262
            m.cyl(V(0, y, 4.0) - d, V(0, y, 4.0) + d, 0.006, U, 4, tint=STEEL, caps=False)
    # The covers: a part of a cylinder above the edge of the roof [3]
    line = [(1.050, 3.715), (1.056, 3.765), (1.035, 3.815), (0.980, 3.890), (0.910, 3.945), (0.820, 3.972), (0.680, 3.982), (0.500, 3.986), (0.500, 3.84)]
    for s in (1, -1):
        m.prism([(s * x, z) for x, z in line], U, (0, y1 - 0.06, 0), (1, 0, 0), (0, 0, 1), y1 - y0 - 0.12, tint=COVER, smooth=40)
        for y in (y0 - 0.02, y1 + 0.02):
            m.tube([(s * 1.05, y, height(1.05) - 0.01), (s * 1.070, y, 3.77), (s * 1.000, y, 3.885), (s * 0.920, y, 3.957), (s * 0.81, y, 3.985), (s * 0.45, y, 3.995)], 0.020, U, 6, tint=RAIL, caps=False)
        for i in range(1, 4):
            y = y0 + (y1 - y0) * i / 4
            m.box((min(s * 1.03, s * 1.068), y - 0.012, 3.73), (max(s * 1.03, s * 1.064), y + 0.012, 3.80), U, tint=TUBE)


def exhaust(m, y):
    """A light box with the pipe of the engine. [1] its upper end is the highest place of the train."""
    m.box((-0.36, y - 0.28, 3.84), (0.36, y + 0.28, 4.20), U, 0.02, tint=LIGHT)
    m.lathe([(0.085, 0), (0.085, 0.110), (0.072, 0.110), (0.070, 0.0)], U, (-0.20, y, 4.20), (0, 0, 1), 16, 30, tint=ALU)
    m.cyl((-0.20, y, 4.203), (-0.20, y, 4.206), 0.072, "hole", 10)
    for s in (-1, 1):
        for i in range(5):
            z = 3.93 + i * 0.045
            a, b = sorted((s * 0.36, s * 0.366))
            m.box((a, y - 0.20, z), (b, y + 0.20, z + 0.018), U, tint=TUBE)


def vent(m, y):
    """Two flat black caps beside each other. [3]"""
    for s in (-1, 1):
        x = s * 0.62
        z = height(x)
        m.lathe([(0.11, -0.03), (0.11, 0.015), (0.170, 0.018), (0.178, 0.034), (0.135, 0.056), (0, 0.062)], U, (x, y, z), (s * 0.10, 0, 1), 8, 20, tint=TUBE, start=math.pi / 8)


def box(m, y):
    m.box((-0.16, y - 0.13, 3.87), (0.16, y + 0.13, 3.985), U, 0.015, tint=GREY)
    m.cyl((0, y, 3.98), (0, y, 4.02), 0.05, U, 10, tint=TUBE)


def antenna(m, y):
    m.prism([(y - 0.12, 3.885), (y + 0.12, 3.885), (y + 0.07, 3.965), (y - 0.02, 3.965)], U, (-0.03, 0, 0), (0, 1, 0), (0, 0, 1), 0.06, 0.010, tint=BLACK)
    m.cyl((0, y + 0.5, 3.88), (0, y + 0.5, 3.93), 0.11, U, 14, tint=LIGHT)


def build(m, car, front):
    e = EQUIPMENT[car]
    for a, b in e["coolers"]:
        cooler(m, a, b)
    for y in e["exhausts"]:
        exhaust(m, y)
    for y in e["vents"]:
        vent(m, y)
    for y in e["boxes"]:
        box(m, y)
    if e["antenna"]:
        antenna(m, e["antenna"])
    # Joints between the sheets of the roof, and a cable duct along the middle
    for y in np.arange(-11.0, 12.1, 2.3):
        if y > front + 0.3:
            for s in (-1, 1):
                p = [(s * x, y, height(x) + 0.004) for x in (1.10, 0.95, 0.774, 0.483, 0.0)]
                m.tube(p, 0.007, U, 4, tint=GREY, caps=False)
