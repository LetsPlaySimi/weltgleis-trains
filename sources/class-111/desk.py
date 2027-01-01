"""The desk of the class 111 after "Führerstand Baureihe 111.jpg" on Wikimedia Commons: green lacquer, five panels that stand around the driver,
a light grey cover above them. All sizes are estimates, and what the small switches are for is partly a guess. Places in the plan: a to the right
of the driver, b away from him."""
import math
import numpy as np
import room
from controls import *
from kit import *
from measures import *
from shapes import *
from sheet import WHITE

X = EYE[0]
# Where the panels stand on the desk, from the left to the right: trains' radio, timetable, speed, brake, and the slant on the right
FEET = [(-0.700, 6.660), (-0.440, 7.030), (-0.130, 7.170), (0.215, 7.170), (0.500, 7.110), (0.735, 6.760)]
LEAN = 0.125  # so far is their upper edge further away
LOW = 0.36  # the last panel is so high at its end, as a part of the others
EDGE = [(-0.740, 6.500), (-0.320, 6.500), (-0.190, 6.690), (0.310, 6.745), (0.385, 6.665), (0.700, 6.665)]  # towards the driver
LEFT = (-0.830, 7.330)  # the cover ends here; on its left there is a lower table
TABLE = 2.560
DIM_, AMBER, RED_, BLUE_, PALE = (0.10, 0.10, 0.10), (0.44, 0.34, 0.12), (0.36, 0.07, 0.06), (0.10, 0.20, 0.38), (0.42, 0.42, 0.38)
LAMPS = [("55", BLUE_, "55"), ("70", BLUE_, "70"), ("85", BLUE_, "85"), ("1000hz", AMBER, "1000|Hz"), ("500hz", RED_, "500|Hz"), ("befehl", PALE, "Befehl|40"), ("sifa", PALE, "Sifa"), ("main", PALE, "Haupt-|schalter"),
         ("train_power", PALE, "Zug-|heizung"), ("ebrake", AMBER, "E-|Bremse"), ("slip", RED_, "Schleu-|dern"), ("doors", AMBER, "Türen"), ("parking", RED_, "Hand-|bremse")]


def curve(points, n=14):
    f = spline(points)
    return [f(t) for t in np.linspace(0, 1, n)]


def at(a, b, z):
    return V(X - a, -b, z)


def moved(line, d):
    """A line that is not closed, d further away from the driver."""
    p = [np.array(q) for q in line]
    n = []
    for a, b in zip(p, p[1:]):
        e = unit(np.append(b - a, 0))
        n.append(np.array([-e[1], e[0]]))
    out = [p[0] + n[0] * d]
    for i in range(1, len(p) - 1):
        m = unit(np.append(n[i - 1] + n[i], 0))[:2]
        out.append(p[i] + m * d / (m @ n[i]))
    return out + [p[-1] + n[-1] * d]


TOPS = moved(FEET, LEAN)
TOPS[-1] = np.array(FEET[-1]) + (TOPS[-1] - np.array(FEET[-1])) * LOW


def frame(i):
    """The place of panel i: right along its foot from the middle, up along its slope. Its outline too."""
    a, b = at(*FEET[i], DESK), at(*FEET[i + 1], DESK)
    c = at(*TOPS[i], TOP)
    f = Frame((a + b) / 2, b - a, c - a)
    flat_ = lambda p: (float((p - f.o) @ f.right), float((p - f.o) @ f.up))
    high = TOP if i < len(FEET) - 2 else DESK + (TOP - DESK) * LOW
    line = [flat_(p) for p in (a, b, at(*TOPS[i + 1], high), c)]
    u0, v0, u1, v1 = *np.min(line, 0), *np.max(line, 0)
    return f, line, (u0, v0, u1, v1)


def panel(k, i):
    f, line, (u0, v0, u1, v1) = frame(i)
    f.view = k.region(u1 - u0 + 0.01, v1 - v0 + 0.01, u0 - 0.005, v0 - 0.005, 0.6)
    f.view.fill([(u0 - 0.005, v0 - 0.005), (u1 + 0.005, v0 - 0.005), (u1 + 0.005, v1 + 0.005), (u0 - 0.005, v1 + 0.005)], GREEN)
    k.plate(k.base, f, line, 0.0)
    return f, line


def green_screws(f, line, d=0.018):
    for p in inset(line, d):
        mark(f.view, *p, 0.0042)


# ---- The panels

def dial_(k, f, u, v, r, ticks, numbers, angle, unit_, needles, low=()):
    """A round instrument with its scale. `ticks` has pairs: from, to, step, and how many steps are between two long ones."""
    g = place(k, f, u, v, 2 * r + 0.002, 2 * r + 0.002, scale=1.9)
    k.plate(k.base, g, circle(0, 0, r, 28), 0.0015, layer=1)
    f = Frame(g(0, 0, 0.0015), g.right, g.up, g.view)
    c = dial(k, f, 0, 0, r, 0.012)
    for lo, hi, step, long in ticks:
        for i in range(round((hi - lo) / step) + 1):
            big = i % long == 0
            a = angle(lo + i * step)
            c.stroke([polar(r * (0.64 if big else 0.71), a), polar(r * 0.81, a)], r * (0.024 if big else 0.012), CREAM)
    for x in numbers:
        p = polar(r * 0.48, angle(x))
        c.text(str(abs(x)), p[0], p[1] - r * 0.055, r * (0.150 if len(numbers) < 9 or max(numbers) < 100 else 0.118), CREAM)
    c.text(unit_, 0, -r * 0.60, r * 0.15, CREAM)
    for y, text, colour in low:
        c.text(text, 0, r * y, r * 0.085, colour)
    for i, (name, colour) in enumerate(needles):
        needle(k, f, 0, 0, name, r * 0.76, colour, 0.0035 + 0.0013 * i, r * 0.034, r * 0.24)
    k.base.lathe([(r * 0.10, 0.0015), (r * 0.10, 0.0068), (0, 0.0072)], "sw_gloss", f(0, 0), f.out, 10, 40)


def lamps(k, f, v):
    pitch = 0.0232
    w = pitch * len(LAMPS) + 0.010
    g = black(k, f, 0, v, w, 0.056, corner=None)
    q = g.view
    for i, (name, colour, text) in enumerate(LAMPS):
        u = pitch * (i - (len(LAMPS) - 1) / 2)
        q.box(u, -0.006, 0.0200, 0.0300, colour)
        words = text.split("|")
        size = 0.0078 if max(map(len, words)) <= 2 else 0.0060 if max(map(len, words)) <= 4 else 0.0042
        for j, word in enumerate(words):
            q.text(word, u, -0.006 - size * 0.36 + ((len(words) - 1) / 2 - j) * (size + 0.0014), size, WHITE if colour in (RED_, BLUE_) else (0.05, 0.05, 0.05))
        # The frame around the writing shines
        m = k.part(f"lamp_{name}", g.stand(u, -0.006))
        a, b, t, h = 0.0102, 0.0152, 0.0022, 0.0012
        for p in (rect(-a, b - t, a, b), rect(-a, -b, a, -b + t), rect(-a, -b + t, -a + t, b - t), rect(a - t, -b + t, a, b - t)):
            m.add([g(u + s, x - 0.006, h) for s, x in p], "sw_plate")
    for i in range(len(LAMPS) + 1):
        u = pitch * (i - len(LAMPS) / 2)
        block(k.base, lambda a, b, d: g(a, b, d), (u - 0.0008, -0.023, 0.0), (u + 0.0008, 0.022, 0.006), "sw_plate")
    # A small roof against the sun
    block(k.base, lambda a, b, d: g(a, b, d), (-w / 2, 0.0115, 0.0), (w / 2, 0.0240, 0.013), "sw_plate")


def panels(k):
    # Line voltage, current of the motors and the train radio
    f, line = panel(k, 0)
    green_screws(f, line)
    f.view.raise_box(0, 0.10, 0.35, 0.17, -0.0003)
    sweep = lambda top, a=45: lambda x: -a + 2 * a * x / top
    dial_(k, f, -0.135, 0.232, 0.047, [(0, 20, 1, 5)], range(0, 21, 5), sweep(20, 110), "kV", [("needle_voltage", "yellow")], [(0.30, "Fahrdraht", CREAM)])
    dial_(k, f, -0.005, 0.240, 0.047, [(0, 600, 20, 5)], range(0, 601, 100), sweep(600, 110), "A", [("needle_current", "yellow")], [(0.30, "Oberstrom", CREAM)])
    f.view.box(0.085, 0.235, 0.062, 0.020, (0.80, 0.80, 0.76))
    f.view.text("111 481-8", 0.085, 0.2315, 0.0100, INK)
    radio(k, f, 0.0, 0.092)
    # The display for the timetable
    f, line = panel(k, 1)
    terminal(k, f, 0.0, 0.158, 0.290, 0.246, "table", WHITE, ("1", "2"), sticker=True)
    # Force and speed
    f, line = panel(k, 2)
    green_screws(f, line, 0.014)
    f.view.stroke([(-0.030, 0.115), (-0.030, 0.290), (0.030, 0.290), (0.030, 0.115)], 0.0008, (0.25, 0.32, 0.26), closed=True)
    force = lambda x: x * 118 / 150 if x < 0 else x * 116 / 80
    dial_(k, f, -0.092, 0.205, 0.057, [(-150, 0, 10, 5), (0, 80, 5, 2)], (-150, -100, -50, 20, 40, 60, 80), force, "kN", [("needle_force", "yellow")], [(0.18, "Bremsen  Fahren", CREAM), (-0.42, "Lok       Motor", CREAM)])
    dial_(k, f, 0.092, 0.205, 0.057, [(0, 180, 5, 4)], range(0, 181, 20), lambda x: -125 + 250 * x / 180, "km/h", [("needle_speed", "yellow")])
    lamps(k, f, 0.075)
    # The brake
    f, line = panel(k, 3)
    green_screws(f, line, 0.014)
    bar_ = lambda top: lambda x: -135 + 270 * x / top
    dial_(k, f, -0.060, 0.205, 0.057, [(0, 12, 0.2, 5)], range(0, 13), bar_(12), "bar", [("needle_reservoir", "red"), ("needle_pipe", "yellow")], [(-0.74, "Hauptluftbehälter", (0.85, 0.12, 0.08)), (-0.86, "Hauptluftleitung", (0.90, 0.75, 0.10))])
    for i, v in ((1, 0.247), (2, 0.160)):
        dial_(k, f, 0.070, v, 0.034, [(0, 10, 0.5, 4)], range(0, 11, 2), bar_(10), "bar", [(f"needle_cylinder_{i}", "red" if i == 1 else "yellow")], [(0.20, f"Drehgestell {i}", CREAM)])
    button(k, f, -0.075, 0.095, "button_lamp_test", "soft", r=0.0125)
    f.view.box(-0.075, 0.066, 0.062, 0.014, (0.05, 0.05, 0.05))
    f.view.text("Lampenprüfung", -0.075, 0.0630, 0.0068)
    f, line = panel(k, 4)
    green_screws(f, line, 0.016)


# ---- The cover above the panels

def cover(k):
    m = k.base
    up = lambda a, b, h=0.0: at(a, b, TOP + h)
    tops = [tuple(p) for p in moved(FEET, LEAN - 0.022)]
    glass = lambda a, z=TOP: -body_front(X - a, z) - IN - 0.004
    # Four of the panels have their cover at one height, the last one has a slope.
    over = tops[:5]
    right = 0.60
    line = [*over, (right, glass(right)), *[(a, glass(a)) for a in np.linspace(right, LEFT[0], 12)[1:-1]], (LEFT[0], glass(LEFT[0]))]
    flat(m, up, line, 0.012, "hood")
    # Its edge towards the driver hangs over the panels a little.
    for a, b in zip(over, over[1:]):
        q = [up(*a, -0.010), up(*b, -0.010), up(*b, 0.012), up(*a, 0.012)]
        m.add(q if newell(np.array(q)) @ (at(0, 6.2, TOP) - q[0]) > 0 else q[::-1], "hood")
        q = [up(*a, -0.010), up(*b, -0.010), up(*(np.array(b) + (0, 0.03)), -0.010), up(*(np.array(a) + (0, 0.03)), -0.010)]
        m.add(q if newell(np.array(q))[2] < 0 else q[::-1], "hood")
    m.tube([up(*p, 0.006) for p in over], 0.0095, "hood", 8)
    # The end on the left: a grey wall down to the table
    p0, p1, p2 = np.array(tops[0]), np.array((LEFT[0], LEFT[1] - 0.25)), np.array((LEFT[0], glass(LEFT[0])))
    low = np.array((FEET[0][0] - 0.030, FEET[0][1] - 0.030))
    for q in ([at(*low, DESK), at(*p0, TOP + 0.012), at(*p1, TOP + 0.012), at(*p1, DESK)], [at(*p1, DESK), at(*p1, TOP + 0.012), at(*p2, TOP + 0.012), at(*p2, DESK)]):
        q = np.array(q)
        m.add(q if newell(q) @ (at(-1.4, 6.6, DESK) - q.mean(0)) > 0 else q[::-1], "hood")
    flat(m, up, [tuple(p0), tuple(p2), tuple(p1)], 0.012, "hood")
    q = np.array([at(*low, DESK), at(*FEET[0], DESK), at(*(np.array(TOPS[0])), TOP), at(*p0, TOP + 0.012)])
    m.add(q if newell(q) @ (at(0, 6.2, TOP) - q.mean(0)) > 0 else q[::-1], "hood")
    m.tube([at(*low, DESK), at(*p0, TOP + 0.006)], 0.0095, "hood", 8)
    grille(m, lambda a, b, h=0.0: up(a, b, h + 0.012), -0.45, 7.325, 0.25, 0.075)
    slant(k, tops)


def body_front(x, z):
    return room.body.front_y(x, z)


def grille(m, f, a, b, w, h):
    """Slots for the warm air."""
    band(m, f, rect(a - w / 2, b - h / 2, a + w / 2, b + h / 2), [(0, 0), (0.001, 0.004), (0.006, 0.004), (0.007, 0.0006)], "sw_pale")
    flat(m, f, rect(a - w / 2 + 0.006, b - h / 2 + 0.006, a + w / 2 - 0.006, b + h / 2 - 0.006), 0.0006, "sw_dark")
    for i in range(7):
        y = b - h / 2 + 0.012 + i * (h - 0.024) / 6
        block(m, f, (a - w / 2 + 0.006, y - 0.0022, 0.0006), (a + w / 2 - 0.006, y + 0.0022, 0.0035), "sw_pale")


def slant(k, tops):
    """The cover on the right comes down towards the driver. On it are the brake of the locomotive and the horn."""
    m = k.base
    high, low = TOP + 0.012, DESK + (TOP - DESK) * LOW + 0.012
    a0, a1 = np.array(tops[4]), np.array(TOPS[5]) - (0.018, 0.0)
    b0, b1 = at(*a0, high), at(*a1, low)
    f = Frame((b0 + b1) / 2, np.cross(b0 - b1, V(0, 0, 1)), b0 - b1)
    half = float(np.linalg.norm(b0 - b1)) / 2
    wide = 0.235
    f.view = k.region(wide + 0.01, 2 * half + 0.16, -0.005, -half - 0.005, 0.6)
    f.view.fill(rect(-0.005, -half - 0.005, wide + 0.005, half + 0.155), COLOURS["pale"])
    line = [(0, -half), (wide, -half), (wide, half + 0.03), (0.10, half + 0.08), (0, half)]
    k.plate(m, f, line, 0.0)
    for p, q in (((0, half), (0, -half)), ((0, -half), (wide, -half))):
        a, b = f(*p), f(*q)
        c = [a, b, V(b[0], b[1], DESK - 0.03 if p[0] != q[0] else b[2] - 0.016), V(a[0], a[1], DESK - 0.03 if p[0] != q[0] else a[2] - 0.016)]
        m.add(c if newell(np.array(c)) @ (at(0.2, 6.3, DESK) - c[0]) > 0 else c[::-1], "sw_pale")
    m.tube([f(0, half, -0.005), f(0, -half, -0.005), f(wide, -half, -0.005)], 0.0085, "sw_pale", 8)
    # The brake of the locomotive
    g = black(k, f, 0.085, 0.105, 0.078, 0.150)
    quadrant(k, g, 0.0, 0.0, "lever_direct", "ball", wide=0.0085, r=0.058)
    for v, s in ((0.052, "0"), (-0.060, "fest")):
        g.view.text(s, 0.026, v, 0.0085)
    g.view.text("Zusatzbremse", 0.0, -0.0715, 0.0070)
    g = black(k, f, 0.090, -0.040, 0.085, 0.070)
    small_lever(k, g, -0.018, 0.006, "switch_horn", "bar", "silver")
    small_lever(k, g, 0.020, 0.006, "switch_desk_light", "bar")
    g.view.text("Pfeife", -0.019, -0.028, 0.0070)
    g.view.text("Instr.-Licht", 0.019, -0.028, 0.0060)
    button(k, f, 0.105, -0.120, "button_reading", "white", r=0.0125)
    # The lamp for reading on its bent neck
    foot = f(0.060, half + 0.030, 0.0)
    m.lathe([(0.030, 0), (0.028, 0.014), (0.015, 0.022)], "sw_gloss", foot, f.out, 16, 40)
    neck = curve([foot + V(0, 0, 0.015), foot + V(0.005, 0.01, 0.075), foot + V(0.055, 0.03, 0.115), foot + V(0.13, 0.035, 0.085), foot + V(0.175, 0.035, 0.050)])
    m.tube(neck, 0.0062, "sw_soft", 7)
    end, way = np.array(neck[-1]), unit(np.array(neck[-1]) - neck[-2])
    m.lathe([(0.010, -0.010), (0.016, 0.0), (0.021, 0.030), (0.0195, 0.030), (0.0, 0.012)], "sw_gloss", end, way, 14, 40)


# ---- The desk itself

def toggles(k, f, u, v, names, angle=0.0, pitch=0.0290):
    """A row of small levers on one black plate, with their names below them."""
    w = pitch * len(names) + 0.008
    g = black(k, f, u, v, w, 0.056, angle, corner=None)
    for i, (name, kind, text) in enumerate(names):
        a = pitch * (i - (len(names) - 1) / 2)
        small_lever(k, g, a, 0.007, name, kind)
        words = text.split("|")
        for j, word in enumerate(words):
            g.view.text(word, a, -0.0165 - 0.0058 * j, 0.0050 if len(word) > 6 else 0.0058)
    return g


def top(k):
    """The green top with everything that stands on it."""
    m = k.base
    line = [*EDGE, *[tuple(p) for p in FEET[::-1]]]
    lo, hi = np.min(line, 0), np.max(line, 0)
    f = Frame(at(0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    f.view = k.region(hi[0] - lo[0] + 0.02, hi[1] - lo[1] + 0.02, lo[0] - 0.01, lo[1] - 0.01, 0.6)
    f.view.fill([(lo[0] - 0.01, lo[1] - 0.01), (hi[0] + 0.01, lo[1] - 0.01), (hi[0] + 0.01, hi[1] + 0.01), (lo[0] - 0.01, hi[1] + 0.01)], GREEN)
    k.plate(m, f, line, 0.0)
    for a, b in (((-0.285, 6.51), (-0.265, 7.108)), ((0.345, 6.70), (0.365, 7.138))):
        f.view.stroke([a, b], 0.0016, (0.10, 0.13, 0.10))
    for p in ((-0.66, 6.53), (-0.31, 6.53), (-0.245, 6.66), (-0.16, 6.72), (0.10, 6.75), (0.29, 6.77), (0.41, 6.69), (0.66, 6.69), (0.40, 7.10), (0.66, 6.84), (-0.295, 7.07), (0.33, 7.05)):
        mark(f.view, *p, 0.0042)
    # Bright metal around its edge
    out = [np.array(p) for p in EDGE]
    far = moved(EDGE, -0.010)
    for i in range(len(EDGE) - 1):
        a, b, c, d = out[i], out[i + 1], far[i + 1], far[i]
        m.add(up_([at(*a, DESK + 0.001), at(*b, DESK + 0.001), at(*c, DESK - 0.003), at(*d, DESK - 0.003)]), "sw_silver")
        q = [at(*d, DESK - 0.003), at(*c, DESK - 0.003), at(*c, DESK - 0.040), at(*d, DESK - 0.040)]
        m.add(q if newell(np.array(q))[1] > 0 else q[::-1], "sw_silver")
    # On the left: air, pantograph, main switch and the train protection
    w = 12
    toggles(k, f, -0.335, 6.920, [("switch_compressor", "bar", "Luft-|presser"), ("switch_fans", "bar", "Lüfter")], w, 0.034)
    toggles(k, f, -0.395, 6.820, [("switch_pantograph", "bar", "Strom-|abnehmer"), ("switch_main", "bar", "Haupt-|schalter"), ("switch_doors", "bar", "Türen")], w, 0.036)
    toggles(k, f, -0.415, 6.735, [("switch_pzb_order", "bar", "PZB|Befehl"), ("switch_pzb_free", "bar", "PZB|Frei"), ("switch_pzb_watchful", "ball", "PZB|Wachsam")], w, 0.036)
    direction(k, f, -0.165, 6.865)
    # The button of the vigilance device
    a, b = -0.145, 7.055
    m.lathe([(0.030, 0), (0.029, 0.004), (0.021, 0.006), (0.020, 0.002)], "sw_plate", f(a, b), f.out, 20, 30)
    k.part("button_sifa", f.stand(a, b)).lathe([(0.0195, 0.002), (0.0195, 0.014), (0.0175, 0.017), (0, 0.0175)], "sw_gloss", f(a, b), f.out, 20, 40)
    # Traction
    g = black(k, f, 0.015, 6.905, 0.082, 0.170, 4)
    quadrant(k, g, 0.0, 0.0, "lever_power", "pear", wide=0.0115, r=0.060)
    for i in range(8):
        g.view.stroke([(0.0190, -0.036 + 0.0103 * i), (0.0190 + 0.004 + 0.0012 * i, -0.036 + 0.0103 * i)], 0.0012)
    for v, s in ((-0.060, "0"), (0.052, "Z")):
        g.view.text(s, 0.028, v, 0.0110)
    # Heating of the train
    g = black(k, f, -0.065, 7.115, 0.085, 0.066, corner=None)
    cam(k, g, 0.0, 0.007, "switch_train_power", 0.040)
    for a, s in ((-0.030, "0"), (0.030, "1")):
        g.view.text(s, a, 0.016, 0.0090)
    g.view.text("Zugheizung", 0, -0.0270, 0.0075)
    toggles(k, f, 0.012, 7.115, [("switch_train_lights", "bar", "Zug-|licht")], 0, 0.034)
    tap_changer(k, f, 0.105, 7.095)
    toggles(k, f, 0.255, 7.105, [("switch_sand", "bar", "Sanden"), ("switch_wheel_slip", "bar", "Schleuder-|schutz"), ("switch_headlamps", "bar", "Spitzen-|licht"), ("switch_tail_lamps", "bar", "Schluss-|licht"), ("switch_cab_light", "bar", "Führer-|raum"), ("switch_heating", "bar", "Hei-|zung")], 0, 0.0285)
    # The brakes
    g = black(k, f, 0.425, 6.970, 0.082, 0.170, -2)
    quadrant(k, g, 0.0, 0.0, "lever_brake", "ball", wide=0.0100, r=0.060)
    for v, s in ((0.060, "Füllen"), (0.026, "Fahrt"), (-0.022, "Bremse"), (-0.060, "Schnell")):
        g.view.text(s, 0.0265, v, 0.0062)
    g = black(k, f, 0.560, 6.890, 0.082, 0.170, 12)
    quadrant(k, g, 0.0, 0.0, "lever_ebrake", "grip", wide=0.0100, r=0.060)
    for i in range(6):
        g.view.stroke([(0.0175, 0.030 - 0.0125 * i), (0.0215 + 0.0016 * i, 0.030 - 0.0125 * i)], 0.0012)
    for v, s in ((0.050, "0"), (-0.060, "max")):
        g.view.text(s, 0.0275, v, 0.0085)
    g.view.text("E-Bremse", 0, 0.0715, 0.0070)
    button(k, f, 0.520, 7.045, "button_overcharge", "white", r=0.0100)
    key(k, f, -0.355, 6.560)


def up_(q):
    return q if newell(np.array(q))[2] > 0 else q[::-1]


def direction(k, f, u, v):
    """Turned around an upright axis, on a bright plate."""
    g = place(k, f, u, v, 0.100, 0.125, 6)
    g.view.fill(rect(-0.05, -0.0625, 0.05, 0.0625), (0.62, 0.62, 0.62))
    k.slab(k.base, g, rounded(rect(-0.050, -0.0625, 0.050, 0.0625), 0.004, 2), 0.0, 0.003, "silver", layer=0)
    for a in (-1, 1):
        for b in (-1, 1):
            mark(g.view, a * 0.043, b * 0.055, 0.0040)
    band(k.base, g, rect(-0.033, -0.040, 0.033, 0.034), [(0, 0.003), (0.001, 0.010), (0.005, 0.010), (0.006, 0.004)], "sw_silver")
    m = k.part("lever_direction", g.stand(0.0, -0.004))
    o = lambda b, h: g(0.0, -0.004 + b, h)
    m.lathe([(0.022, 0.003), (0.021, 0.014), (0.013, 0.020), (0.012, 0.030), (0, 0.032)], "sw_gloss", o(0, 0), g.out, 18, 40)
    m.tube([o(0, 0.024), o(0.016, 0.036), o(0.030, 0.050), o(0.036, 0.062)], [0.0100, 0.0092, 0.0095, 0.0110], "sw_gloss", 10)
    ball(m, o(0.0375, 0.070), 0.0150, g.out, "sw_gloss", 12)
    # The signs are on an arc beyond it.
    arc = place(k, f, u + 0.008, v + 0.105, 0.130, 0.060, 6)
    strip_ = [polar(r, a) for r, angles in ((0.108, np.linspace(-34, 34, 9)), (0.084, np.linspace(34, -34, 9))) for a in angles]
    c = [(x, y - 0.096) for x, y in strip_]
    k.slab(k.base, arc, c, 0.0, 0.002, "plate", layer=0)
    for s, a in (("V", -24), ("0", 0), ("R", 24)):
        x, y = polar(0.096, a)
        arc.view.at(x, y - 0.096, -a).text(s, 0, -0.0052, 0.0145)


def tap_changer(k, f, u, v):
    """The handle with three arms that moves the switch of the transformer by hand."""
    g = black(k, f, u, v, 0.090, 0.080, corner=None)
    for s, a in (("Ab", -0.033), ("Auf", 0.033)):
        g.view.text(s, a, 0.028, 0.0090)
    k.base.lathe([(0.026, 0), (0.024, 0.012), (0.014, 0.016), (0.013, 0.034)], "sw_soft", g(0, 0), g.out, 16, 40)
    m = k.part("switch_tap_changer", g.stand(0, 0))
    m.lathe([(0.0165, 0.030), (0.0165, 0.046), (0.011, 0.051), (0, 0.052)], "sw_gloss", g(0, 0), g.out, 16, 40)
    for a in np.radians((90, 210, 330)):
        p = lambda r, h: g(r * math.cos(a), r * math.sin(a), h)
        m.tube([p(0.010, 0.040), p(0.040, 0.040), p(0.068, 0.030)], [0.0068, 0.0052, 0.0046], "sw_gloss", 7)
        ball(m, p(0.073, 0.029), 0.0095, g.out, "sw_gloss", 10)


def key(k, f, u, v):
    g = place(k, f, u, v, 0.052, 0.046)
    g.view.fill(rect(-0.026, -0.023, 0.026, 0.023), (0.55, 0.55, 0.54))
    k.slab(k.base, g, rect(-0.026, -0.023, 0.026, 0.023, 0.003, 1), 0.0, 0.003, "silver", layer=0)
    for a in (-1, 1):
        for b in (-1, 1):
            mark(g.view, a * 0.021, b * 0.018)
    k.base.lathe([(0.014, 0.003), (0.0135, 0.007), (0.009, 0.008), (0.009, 0.004)], "sw_silver", g(0, 0), g.out, 18, 40)
    k.part("lock_key", g.stand(0, 0)).lathe([(0.0088, 0.0055), (0, 0.0056)], "sw_dark", g(0, 0), g.out, 12)
    m = k.part("switch_key", g.stand(0, 0))
    m.cyl(g(0, 0, 0.004), g(0, 0, 0.030), 0.0042, "sw_steel", 10)
    bow = rounded(rect(-0.014, 0, 0.014, 0.030), 0.010, 4)
    leaf(m, lambda a, b, h=0.0: g(h - 0.002, a, 0.028 + b), bow, 0.004, "sw_steel", 0.001)
    leaf(m, lambda a, b, h=0.0: g(-h - 0.002, -a, 0.028 + b), bow, 0.001, "sw_steel", 0.0005)


# ---- Below and beside the desk

def below(k):
    m = k.base
    under = DESK - 0.040
    back = 7.12

    def wall(a, b, z0=FLOOR, z1=under, mat="hood"):
        """Upright, and seen from the side on the left when one goes from a to b."""
        m.add([at(*a, z0), at(*b, z0), at(*b, z1), at(*a, z1)][::1], mat)
        m.add([at(*a, z0), at(*b, z0), at(*b, z1), at(*a, z1)][::-1], mat)

    # A box on each side of the knees
    for line in ([(-0.72, 7.2), (-0.72, 6.53), (-0.36, 6.53), (-0.30, 6.62), (-0.30, back)], [(0.40, back), (0.40, 6.72), (0.68, 6.72), (0.90, 6.72)], ):
        for a, b in zip(line, line[1:]):
            wall(a, b)
    wall((-0.30, back), (0.40, back), mat="kick")
    # The underside of the top
    m.add([at(a, b, under) for a, b in ((-0.32, 6.60), (0.42, 6.74), (0.42, back), (-0.32, back))][::-1], "kick")
    for q in ([at(-0.32, 6.60, under), at(0.42, 6.74, under), at(0.42, back, under), at(-0.32, back, under)],):
        m.add(q if newell(np.array(q))[2] < 0 else q[::-1], "kick")
    cup = lambda a, z, d=0.0: at(a, 6.72 - d, z)
    room.cupboard(m, lambda x, z, d=0.0: V(x, -6.72 + d, z), X - 0.67, X - 0.42, FLOOR + 0.10, 2.34)
    # The foot rest with the pedal of the vigilance device
    f = Frame(at(0.05, 6.72, FLOOR + 0.035), (-1, 0, 0), (0, -1, 0.42))
    k.base.add([f(-0.33, 0, 0), f(0.33, 0, 0), f(0.33, 0.34, 0), f(-0.33, 0.34, 0)], "chequer")
    q = [f(-0.33, 0, 0), f(0.33, 0, 0), at(0.38, 6.72, FLOOR), at(-0.28, 6.72, FLOOR)]
    k.base.add(q if newell(np.array(q))[1] > 0 else q[::-1], "sw_steel")
    p = k.part("pedal_sifa", f.stand(0.0, 0.06, 0.004))
    block(p, f, (-0.15, 0.06, 0.006), (0.15, 0.27, 0.020), "sw_soft")
    for i in range(8):
        block(p, f, (-0.145, 0.075 + 0.025 * i, 0.020), (0.145, 0.083 + 0.025 * i, 0.0225), "sw_black")
    # On the left the lower table for the second seat, with the heater below it
    z = TABLE
    up = lambda a, b, h=0.0: at(a, b, z + h)
    front = [(-1.985, 6.85), (-0.80, 6.85)]
    line = [(-1.990, 6.86), (LEFT[0] + 0.05, 6.86), (LEFT[0] + 0.05, 7.40), *[(a, -body_front(X - a, z) - IN - 0.004) for a in np.linspace(LEFT[0], -1.90, 9)], (-1.985, 7.18)]
    flat(m, up, line, 0.0, "desk")
    m.add([at(-2.0, 6.86, z), at(LEFT[0] + 0.05, 6.86, z), at(LEFT[0] + 0.05, 6.85, z - 0.006), at(-2.0, 6.85, z - 0.006)][::-1], "sw_silver")
    q = [at(-2.0, 6.85, z - 0.006), at(LEFT[0] + 0.05, 6.85, z - 0.006), at(LEFT[0] + 0.05, 6.85, z - 0.040), at(-2.0, 6.85, z - 0.040)]
    m.add(q if newell(np.array(q))[1] > 0 else q[::-1], "sw_silver")
    q = [at(-2.0, 7.02, FLOOR), at(-0.70, 7.02, FLOOR), at(-0.70, 7.02, z - 0.03), at(-2.0, 7.02, z - 0.03)]
    m.add(q if newell(np.array(q))[1] > 0 else q[::-1], "hood")
    room.cupboard(m, lambda x, z_, d=0.0: V(x, -7.02 + d, z_), X + 0.86, X + 1.28, FLOOR + 0.08, 2.40, slots=(1.96, 2.30))
    room.cupboard(m, lambda x, z_, d=0.0: V(x, -7.02 + d, z_), X + 1.34, X + 1.76, FLOOR + 0.08, 2.40)
    # The receiver of the radio stands on the table.
    block(m, lambda a, b, h: at(-0.93 + a, 6.985 + b, z + h), (-0.035, -0.030, 0), (0.035, 0.040, 0.020), "sw_soft")
    block(m, lambda a, b, h: at(-0.93 + a, 7.000 + b * 0.97 + h * 0.18, z + h), (-0.026, -0.020, 0.015), (0.026, 0.020, 0.205), "sw_gloss")
    block(m, lambda a, b, h: at(-0.93 + a, 6.978 + b + h * 0.18, z + h), (-0.028, -0.020, 0.140), (0.028, 0.020, 0.205), "sw_gloss")
    m.tube(curve([at(-0.93, 6.975, z + 0.03), at(-0.96, 6.92, z + 0.012), at(-1.03, 6.94, z + 0.010), at(-1.05, 7.03, z + 0.010), at(-1.00, 7.07, z + 0.012)]), 0.0045, "sw_soft", 6)


def beside(k):
    """A plate with the switches of the wipers on the wall between windscreen and window."""
    w = room.inside_wall(-1)
    a, b, c = w(-6.96, 3.17, 0.002), w(-6.86, 3.17, 0.002), w(-6.96, 3.35, 0.002)
    f = Frame((a + b) / 2, b - a, c - a)
    g = place(k, f, 0, 0, 0.100, 0.330, scale=0.6)
    g.view.fill(rect(-0.05, -0.165, 0.05, 0.165), (0.80, 0.77, 0.67))
    k.slab(k.base, g, rounded(rect(-0.050, -0.165, 0.050, 0.165), 0.004, 2), 0.0, 0.004, "pale", layer=0)
    for s in (-1, 1):
        for v in (-0.157, 0.030, 0.157):
            mark(g.view, s * 0.042, v, 0.0040)
    h = toggles(k, Frame(g(0, 0, 0.004), g.right, g.up), 0, 0.100, [("switch_foot_heating", "bar", "Fuß-|heizung"), ("switch_window_heating", "bar", "Fenster-|heizung")], 0, 0.034)
    h = black(k, Frame(g(0, 0, 0.004), g.right, g.up), 0, -0.060, 0.062, 0.150)
    knob(k, h, 0.0, 0.040, "switch_washer", 0.013)
    h.view.text("Wascher", 0, 0.0145, 0.0070)
    h.view.text("Wischer", 0, -0.0665, 0.0075)
    k.base.lathe([(0.020, 0), (0.019, 0.010), (0.012, 0.014)], "sw_gloss", h(0, -0.030), h.out, 16, 40)
    m = k.part("switch_wipers", h.stand(0, -0.030))
    m.lathe([(0.0115, 0.010), (0.0115, 0.022), (0, 0.024)], "sw_gloss", h(0, -0.030), h.out, 14, 40)
    m.tube([h(0, -0.030, 0.017), h(0, 0.000, 0.019), h(0, 0.014, 0.026)], 0.0050, "sw_gloss", 8)
    ball(m, h(0, 0.016, 0.034), 0.0105, h.out, "sw_gloss", 10)


def build():
    k = Kit()
    room.build(k)
    panels(k)
    cover(k)
    top(k)
    below(k)
    beside(k)
    room.keep_inside(k.base)
    base, parts = k.finish()
    return base, parts, k.sheet, k.flat
