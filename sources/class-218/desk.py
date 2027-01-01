"""The desk of the class 218 after "Führerstand BR218.jpg" on Wikimedia Commons: a black top with the handwheel for the power, in front of it a
leaning panel with the speed and the switches, the display for the timetable on the left, and the two brake valves on the right. What is out of
sight in the photo is an estimate, and so are the sizes. Places: u to the right of the driver (-x), v away from him."""
import math
import numpy as np
import cab
import room
from cab import Frame, Kit, ball, block, button, knob, toggle
from measures import *
from shapes import *
from sheet import COLOURS, WHITE

X = EYE[0]
LINE = -6.900  # where the leaning panel stands on the desk
FRONT = -6.370  # the edge towards the driver
LEFT = -0.10  # the driver's desk ends here, to its left it is less deep
RIGHT = -1.47
NOTCHES = 15
up_ = lambda x: X - x  # from x in the vehicle to u


def dial(k, f, u, v, r, top, step, small, unit, needles, numbers=None, text=None, tone=(0.035, 0.035, 0.037)):
    """A round instrument: a ring of metal, a scale over 270 degrees, and needles that stand at 0 when they are not turned."""
    g = f.view.at(u, v)
    g.disc(0, 0, r, tone)
    turn = lambda x: math.radians(225 - 270 * x / top)
    at = lambda q, a: (q * math.cos(a), q * math.sin(a))
    for i in range(round(top / small) + 1):
        x = i * small
        long = abs(x / step - round(x / step)) < 1e-6
        g.stroke([at(r * 0.94, turn(x)), at(r * (0.78 if long else 0.86), turn(x))], r * (0.022 if long else 0.012))
    for i in range(round(top / (numbers or step)) + 1):
        x = i * (numbers or step)
        p = at(r * 0.60, turn(x))
        g.text(f"{x:g}", p[0], p[1] - r * 0.07, r * (0.21 if top < 100 else 0.18))
    g.text(unit, 0, -r * 0.52, r * 0.19)
    if text:
        g.text(text, 0, r * 0.28, r * 0.15)
    k.base.lathe([(r + 0.009, 0), (r + 0.009, 0.008), (r + 0.005, 0.013), (r + 0.001, 0.013), (r, 0.0050)], "sw_black", f(u, v), f.out, 36, 40)
    k.plate(k.base, f, circle(u, v, r + 0.0002, 36), 0.0032)
    for i, (name, colour) in enumerate(needles):
        m = k.part(name, f.pivot(u, v, 0.0050 + 0.0015 * i))
        a = math.radians(225)
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        w = max(0.0016, r * 0.03)
        p = [d * r * 0.88, d * r * 0.2 + n * w, -d * r * 0.25 + n * w * 1.7, -d * r * 0.25 - n * w * 1.7, d * r * 0.2 - n * w]
        room.flat(m, lambda a_, b_, h=0.0: f(u + a_, v + b_, 0.0050 + 0.0015 * i + h), [tuple(q) for q in p], 0.0006, "sw_" + colour)
        m.lathe([(r * 0.11, 0), (r * 0.10, 0.0022), (0, 0.0026)], "sw_black", f(u, v, 0.0052 + 0.0015 * i), f.out, 12, 40)


def handwheel(k, f, u, v):
    """The wheel that sets the power in 15 notches. Its numbers are on a disc below it that turns with it."""
    g = f.view.at(u, v)
    g.disc(0, 0, 0.118, (0.06, 0.062, 0.066))
    g.ring(0, 0, 0.1165, 0.0012, (0.45, 0.46, 0.47))
    # The notches: fixed on the desk, a white mark on the wheel points at them
    for i in range(NOTCHES + 1):
        a = math.radians(90 - 300 * i / NOTCHES)
        c, s = math.cos(a), math.sin(a)
        g.stroke([(0.094 * c, 0.094 * s), (0.084 * c, 0.084 * s)], 0.0012)
        g.text(str(i), 0.105 * c, 0.105 * s - 0.005, 0.0135)
    k.base.lathe([(0.055, 0), (0.052, 0.018), (0.040, 0.028)], "sw_black", f(u, v), f.out, 24, 40)
    m = k.part("lever_power", f.stand(u, v))
    at = lambda q, a, h: f(u + q * math.cos(a), v + q * math.sin(a), h)
    m.lathe([(0.030, 0.020), (0.030, 0.070), (0.036, 0.078), (0.036, 0.094), (0.030, 0.100)], "sw_black", f(u, v), f.out, 20, 40)
    m.lathe([(0.030, 0.099), (0.027, 0.106), (0.015, 0.111), (0, 0.112)], "sw_silver", f(u, v), f.out, 20, 60)
    n = 48
    ring = [at(0.172, 2 * math.pi * i / n, 0.088) for i in range(n)]
    m.tube(ring, 0.0125, "sw_soft", 10, closed=True, caps=False)
    for a in (90, 210, 330):
        a = math.radians(a)
        m.tube([at(0.028, a, 0.086), at(0.09, a, 0.080), at(0.165, a, 0.087)], [0.013, 0.0105, 0.0095], "sw_black", 8)
    # The pointer
    a = math.radians(90)
    q = [at(0.030, a + 0.20, 0.021), at(0.030, a - 0.20, 0.021), at(0.080, a - 0.02, 0.006), at(0.080, a + 0.02, 0.006)]
    m.add(q if newell(np.array(q)) @ f.out > 0 else q[::-1], "sw_white")


def crank(k, f, u, v, name, l, mat="sw_brass", knob_="sw_brass"):
    """A handle that is turned around an upright axis, such as that for the direction."""
    k.base.lathe([(0.040, 0), (0.038, 0.010), (0.026, 0.014)], "sw_black", f(u, v), f.out, 20, 40)
    m = k.part(name, f.stand(u, v))
    m.lathe([(0.019, 0.010), (0.018, 0.040), (0.014, 0.046), (0, 0.047)], mat, f(u, v), f.out, 16, 40)
    m.tube([f(u, v, 0.034), f(u, v + l * 0.3, 0.042), f(u, v + l * 0.7, 0.048), f(u, v + l, 0.048)], [0.011, 0.0085, 0.0075, 0.0085], mat, 10)
    ball(m, f(u, v + l, 0.050), 0.0155, f.out, knob_, 14)


def valve(k, f, u, v, name, high, l, grip, mark):
    """A brake valve: a cast body with its pipes, and on top a handle that is turned."""
    b = k.base
    b.lathe([(0.052, 0), (0.052, 0.012), (0.036, 0.018), (0.034, high * 0.45), (0.046, high * 0.5), (0.046, high * 0.78), (0.036, high * 0.84), (0.034, high)], "sw_silver", f(u, v), f.out, 22, 40)
    for a in range(6):
        a = a * math.pi / 3
        b.cyl(f(u + 0.041 * math.cos(a), v + 0.041 * math.sin(a), high * 0.78), f(u + 0.041 * math.cos(a), v + 0.041 * math.sin(a), high * 0.84), 0.0055, "sw_steel", 6)
    b.tube([f(u + 0.03, v, high * 0.35), f(u + 0.075, v, high * 0.35), f(u + 0.095, v + 0.01, high * 0.22), f(u + 0.098, v + 0.01, -0.01)], 0.011, "sw_steel", 8)
    b.tube([f(u, v + 0.03, high * 0.62), f(u, v + 0.08, high * 0.60), f(u, v + 0.095, high * 0.4), f(u, v + 0.095, -0.01)], 0.009, "sw_brass", 8)
    m = k.part(name, f.stand(u, v, high))
    m.lathe([(0.030, 0.0), (0.030, 0.014), (0.022, 0.022), (0.012, 0.030), (0, 0.031)], "sw_brass" if mark else "sw_black", f(u, v, high), f.out, 18, 40)
    # At 0 the handle points to the driver.
    m.tube([f(u, v, high + 0.012), f(u, v - l * 0.35, high + 0.018), f(u, v - l * 0.55, high + 0.022)], [0.0125, 0.0100, 0.0095], "sw_steel", 10)
    a, c = f(u, v - l * 0.5, high + 0.021), f(u, v - l, high + 0.026)
    m.lathe([(0, 0), (0.010, 0), (0.0155, l * 0.10), (0.0170, l * 0.30), (0.0150, l * 0.45), (0.0085, l * 0.5), (0, l * 0.5)], grip, a, c - a, 14, 60)


def top(k):
    """The black plate that the driver has in front of him."""
    m = k.base
    g = k.sheet.region(4, 4, up_(LEFT) - 0.01, -0.54, 1.395, 0.56)
    f0 = Frame((X, LINE, DESK), (-1, 0, 0), (0, -1, 0), g)
    deep = FRONT - LINE
    line = rounded([(up_(LEFT), -deep), (up_(RIGHT), -deep), (up_(RIGHT), 0.0), (up_(LEFT), 0.0)], [0.05, 0.02, 0, 0], 5)
    k.slab(m, f0, line, -0.035, 0.0, "soft", layer=0)
    f = f0
    # The plate with the handles is screwed on.
    plate = rect(-0.47, -0.505, 0.40, -0.085, 0.015, 3)
    k.slab(m, f0, plate, 0.0, 0.004, "black", layer=1)
    f = Frame(f0(0, 0, 0.004), f0.right, f0.up, g)
    for u in (-0.45, -0.03, 0.38):
        for v in (-0.49, -0.10):
            g.screw(u, v)
    handwheel(k, f, 0.06, -0.300)
    # The direction: a brass handle
    u, v = -0.285, -0.335
    crank(k, f, u, v, "lever_reverser", 0.105)
    for a, s in ((40, "R"), (0, "0"), (-40, "V")):
        q = math.radians(90 + a)
        g.text(s, u + 0.062 * math.cos(q), v + 0.062 * math.sin(q) - 0.007, 0.019)
    # The key, and the hydrodynamic brake
    u, v = -0.400, -0.190
    k.base.lathe([(0.020, 0), (0.019, 0.006), (0.009, 0.008), (0.009, 0.002)], "sw_silver", f(u, v), f.out, 18, 40)
    lock = k.part("lock_key", f.stand(u, v))
    lock.lathe([(0.0085, 0.0045), (0, 0.0046)], "sw_dark", f(u, v), f.out, 12)
    key = k.part("switch_key", f.stand(u, v))
    key.cyl(f(u, v, 0.004), f(u, v, 0.030), 0.0042, "sw_steel", 10)
    room.leaf(key, lambda a, b, h=0.0: f(u + h - 0.002, v + a, 0.028 + b), rounded(rect(-0.014, 0, 0.014, 0.030), 0.010, 4), 0.004, "sw_steel", 0.001)
    room.leaf(key, lambda a, b, h=0.0: f(u - h - 0.002, v - a, 0.028 + b), rounded(rect(-0.014, 0, 0.014, 0.030), 0.010, 4), 0.001, "sw_steel", 0.0005)
    for s, a in (("0", 90), ("1", 0)):
        q = math.radians(a)
        g.text(s, u + 0.030 * math.cos(q), v + 0.030 * math.sin(q) - 0.005, 0.013)
    u, v = -0.400, -0.345
    g.box(u, v, 0.016, 0.170, (0.012, 0.012, 0.012))
    m = k.part("lever_dynamic", f.stand(u, v, -0.10))
    m.cyl(f(u, v, -0.02), f(u, v, 0.055), 0.0062, "sw_steel", 10)
    ball(m, f(u, v, 0.066), 0.0165, f.out, "sw_black", 14)
    for i in range(5):
        g.stroke([(u + 0.014, v + 0.072 - 0.036 * i), (u + 0.022, v + 0.072 - 0.036 * i)], 0.0012)
    g.text("0", u + 0.032, v + 0.066, 0.013)
    g.text("H-Br.", u, v - 0.110, 0.014)
    # On both sides of the wheel rows of small switches
    for i, name in enumerate(("heating", "compressor", "sand_rail")):
        toggle(k, f, 0.285, -0.175 - 0.075 * i, f"switch_{name}", "bar")
    for i, s in enumerate(("Zugheizung", "Luftpresser", "Gleitschutz")):
        g.text(s, 0.342, -0.179 - 0.075 * i, 0.011)
    button(k, f, -0.185, -0.445, "button_sand", "black", r=0.019)
    g.text("Sanden", -0.185, -0.485, 0.013)
    button(k, f, 0.330, -0.445, "button_horn", "black", r=0.019)
    g.text("Typhon", 0.330, -0.485, 0.013)
    # The brake valves on the right, and the parking brake
    f = f0
    valve(k, f, 0.640, -0.300, "lever_brake", 0.115, 0.190, "sw_soft", True)
    for a, s in ((-52, "Fü"), (-26, "Fa"), (40, "Vb"), (72, "Sb")):
        q = math.radians(-90 + a)
        g.text(s, 0.640 + 0.088 * math.cos(q), -0.300 + 0.088 * math.sin(q) - 0.005, 0.015)
    valve(k, f, 0.645, -0.085, "lever_direct", 0.150, 0.150, "sw_wood", False)
    g.text("Zusatzbremse", 0.510, -0.055, 0.012)
    button(k, f, 0.470, -0.405, "button_parking", "red", lambda q: q.text("P", 0, -0.005, 0.016, COLOURS["white"]), 0.0140, lamp="lamp_parking")
    g.text("Federspeicher", 0.470, -0.440, 0.011)
    k.base.lathe([(0.030, 0), (0.030, 0.012), (0.018, 0.014), (0.018, 0.020)], "sw_yellow", f(0.470, -0.215), f.out, 20, 40)
    stop = k.part("button_emergency", f.stand(0.470, -0.215))
    stop.lathe([(0.014, 0.014), (0.014, 0.026), (0.026, 0.030), (0.028, 0.038), (0.020, 0.046), (0, 0.048)], "sw_red", f(0.470, -0.215), f.out, 22, 50)
    g.text("Nothalt", 0.470, -0.270, 0.013)


def panel(k):
    """The leaning panel with the speed, the lamps and the switches, in two pieces."""
    lean = (0, -(0.14), SHELF - DESK)
    high = math.hypot(0.14, SHELF - DESK)
    g = k.sheet.region(4, 940, up_(LEFT) - 0.02, 0, 1.262, high)
    f = Frame((X, LINE, DESK), (-1, 0, 0), lean, g)
    k.slab(k.base, f, [(up_(LEFT) - 0.02, 0), (0.72, 0), (0.72, high), (up_(LEFT) - 0.02, high)], -0.02, 0.0, "black", layer=0)
    for u in (-0.52, -0.12, 0.34, 0.70):
        for v in (0.012, high - 0.012):
            g.screw(u, v)
    # Twelve switches with round knobs in two rows
    names = (("lamps_front", "lamps_rear", "lamp_top", "light_cab", "light_desk", "light_engine"), ("wiper", "washer", "heat_cab", "fan", "coolers", "fuel_pump"))
    signs = (("Spitze", "Schluss", "Fern", "Führerr.", "Pult", "Masch."), ("Wischer", "Wascher", "Heizung", "Lüfter", "Kühler", "Kraftst."))
    for r in range(2):
        for i in range(6):
            u, v = -0.462 + 0.062 * i, 0.205 - 0.105 * r
            toggle(k, f, u, v, f"switch_{names[r][i]}", "ball")
            g.text(signs[r][i], u, v - 0.038, 0.0115)
    # Lamps of the train protection: there is no such system in the simulation yet, so they stay dark.
    for i, (s, c) in enumerate((("85", "blue"), ("70", "blue"), ("55", "blue"), ("1000 Hz", "yellow"), ("500 Hz", "red"), ("Befehl 40", "white"))):
        u, v = -0.070 + 0.044 * (i % 3), 0.215 - 0.048 * (i // 3)
        dark = tuple(0.25 * q + 0.02 for q in COLOURS[c])
        g.box(u, v, 0.040, 0.038, (0.10, 0.10, 0.105))
        g.box(u, v, 0.036, 0.034, dark)
        g.text(s, u, v - 0.004, 0.0125 if len(s) < 3 else 0.0078)
    for i, (name, s) in enumerate((("watchful", "Wachsam"), ("free", "Frei"), ("order", "Befehl"))):
        u = -0.070 + 0.044 * i
        button(k, f, u, 0.100, f"button_pzb_{name}", ("yellow", "black", "black")[i], r=0.0125)
        g.text(s, u, 0.072, 0.0105)
    dial(k, f, 0.190, 0.150, 0.088, 160, 20, 5, "km/h", [("needle_speed", "white")])
    dial(k, f, 0.382, 0.170, 0.056, 200, 50, 10, "kN", [("needle_force", "white")], text="Zugkraft")
    dial(k, f, 0.382 + 0.15, 0.170, 0.056, 1600, 400, 100, "1/min", [], text="Motor")
    for i, (name, s, c) in enumerate((("engine_start", "Motor ein", "green"), ("engine_stop", "Motor aus", "red"), ("lamp_test", "Prüfen", "white"), ("fault", "Störung", "yellow"))):
        u = 0.350 + 0.082 * i
        button(k, f, u, 0.062, f"button_{name}", c, r=0.0125)
        g.text(s, u, 0.034, 0.0105)
    ball(k.base, f(0.655, 0.20, 0.004), 0.011, f.out, "sw_green", 12)
    # To the left
    w = 1.33
    g = k.sheet.region(2310, 4, 0, 0, w, high, 0.80)
    f = Frame((LEFT + 0.02 + w, LINE, DESK), (-1, 0, 0), lean, g)
    k.slab(k.base, f, rect(0, 0, w, high), -0.02, 0.0, "black", layer=0)
    for u in (0.10, 0.19, 0.28, 0.37, 0.46):
        knob(k, f, u, 0.10, f"switch_heater_{round(u * 100)}", 0.018)
        g.text(("Gebläse", "Fuß", "Scheibe", "Warm", "Kalt")[round((u - 0.10) / 0.09)], u, 0.060, 0.012)
    dial(k, f, 0.15, 0.205, 0.042, 120, 20, 10, "°C", [], 40, "Wasser")
    dial(k, f, 0.27, 0.205, 0.042, 10, 2, 1, "bar", [], 2, "Öl")
    dial(k, f, 0.39, 0.205, 0.042, 120, 20, 10, "V", [], 40, "Batterie")
    timetable(k, f, 1.05, 0.165)


def timetable(k, f, u, v):
    """The display for the timetable, in a housing that was added later and leans more than the panel."""
    o = f(u, v - 0.13, 0.03)
    g = k.sheet.region(2310, 420, -0.17, -0.005, 0.34, 0.27)
    h = Frame(o, (-1, 0.22, 0), (0, -0.55, 0.83), g)
    line = rect(-0.170, 0.0, 0.170, 0.260, 0.012, 3)
    hole = rect(-0.1295, 0.0345, 0.1295, 0.2285)
    k.slab(k.base, h, line, -0.045, 0.012, "bezel", hole=[*hole], layer=1)
    back = [h(*p, -0.045) for p in ccw(line)]
    k.base.add(back[::-1], "sw_black")
    cab.screen(k, h, 0.0, 0.1315, 0.256, 0.192, "screen_timetable", 0.004)
    k.base.add([h(*p, 0.001) for p in rect(-0.135, 0.030, 0.135, 0.233)], "sw_dark")
    top_ = Frame(h(0, 0, 0.012), h.right, h.up, g)
    for i in range(8):
        for v_ in (0.018, 0.246):
            g.box(-0.115 + 0.0329 * i, v_, 0.022, 0.012, (0.30, 0.31, 0.32), 0.0010)
    for s in (-1, 1):
        for i in range(5):
            g.box(s * 0.151, 0.070 + 0.030 * i, 0.016, 0.016, (0.30, 0.31, 0.32), 0.0010)
    # An arm holds it.
    k.base.cyl(f(u, v - 0.02, 0.0), h(0, 0.12, -0.045), 0.022, "sw_black", 12)


def pillar(k):
    """Between windscreen and side window: the pressures, where the driver always sees them."""
    g = k.sheet.region(3400, 420, 0, 0, 0.19, 0.43)
    f = Frame((-1.090, -7.000, 2.985), (-0.80, 0.60, 0), (0.10, -0.05, 1.0), g)
    f = Frame(f.o, f.right, (0.10, 0.16, 1.0), g)
    k.slab(k.base, f, rect(0, 0, 0.19, 0.43, 0.012, 3), -0.03, 0.0, "black", layer=0)
    for u in (0.015, 0.175):
        for v in (0.015, 0.415):
            g.screw(u, v)
    dial(k, f, 0.095, 0.325, 0.062, 10, 2, 0.5, "bar", [("needle_pipe", "red")], text="Leitung")
    dial(k, f, 0.095, 0.165, 0.062, 10, 2, 0.5, "bar", [("needle_cylinder", "white")], text="Zylinder")
    g.text("Bremse", 0.095, 0.050, 0.022)


def below(k):
    """Shelf, cupboards under the desk, room for the legs, pedal."""
    m = k.base
    y1 = LINE - 0.14
    # The shelf below the windscreens: as far as the glass
    xs = np.linspace(-1.40, 1.40, 15)
    import body
    far = [V(x, max(body.front_y(x, SHELF) + 0.03, -7.75), SHELF) for x in xs if abs(x) < 1.28]
    near = [V(p[0], y1 + 0.004, SHELF) for p in far]
    near[0], near[-1] = V(-1.45, y1 + 0.004, SHELF), V(1.45, y1 + 0.004, SHELF)
    for i in range(len(far) - 1):
        q = [near[i], near[i + 1], far[i + 1], far[i]]
        m.add(q if newell(np.array(q))[2] > 0 else q[::-1], "hood")
    m.tube([V(-1.44, y1 + 0.006, SHELF), V(0, y1 + 0.006, SHELF), V(1.44, y1 + 0.006, SHELF)], 0.010, "sw_soft", 8)
    # A funnel of sheet metal blows warm air at each windscreen.
    for s in (-1, 1):
        for x0 in (0.55,):
            q = [(s * (x0 - 0.10), 0.09), (s * (x0 + 0.10), 0.09), (s * (x0 + 0.03), 0.0), (s * (x0 - 0.03), 0.0)]
            a = [V(x, -7.40 + 0.0 * z, SHELF + z) for x, z in q]
            b = [p + V(0, 0.035, 0) for p in a]
            for p in (b, a[::-1]):
                m.add(p if newell(np.array(p))[1] * (1 if p is b else -1) > 0 else p[::-1], "sw_silver")
            for i in range(4):
                j = (i + 1) % 4
                p = np.array([a[i], a[j], b[j], b[i]])
                m.add(p if newell(p) @ (p.mean(0) - sum(a + b) / 8) > 0 else p[::-1], "sw_silver")
    # Left of the driver: a cupboard with the desk on it
    yc = LINE + 0.19
    m.box((LEFT, yc - 0.60, FLOOR), (1.47, yc - 0.01, DESK - 0.03), "lining")
    m.box((LEFT - 0.01, LINE - 0.01, DESK - 0.032), (1.48, yc + 0.02, DESK - 0.002), "sw_soft")
    at = lambda x, z, d=0.0: V(x, yc - 0.01 + d, z)
    for x0, x1 in ((0.00, 0.66), (0.71, 1.38)):
        o = rect(x0, FLOOR + 0.09, x1, DESK - 0.09, 0.012, 3)
        room.band(m, at, inset(o, -0.005), [(0, 0.0008), (0.006, 0.0008)], "sw_dark")
        room.leaf(m, at, o, 0.014, "lining", 0.005)
        m.lathe([(0.019, 0), (0.019, 0.010), (0.016, 0.017), (0, 0.018)], "sw_black", at(x0 + 0.05, 2.25, 0.014), (0, 1, 0), 12, 40)
    # The cheek to the driver's left, with sockets and covers as in the photo
    m.box((LEFT - 0.03, LINE - 0.10, FLOOR), (LEFT, FRONT - 0.03, DESK - 0.035), "lining")
    side = lambda y, z, d=0.0: V(LEFT - 0.03 - d, y, z)
    for y, z in ((-6.62, 2.42), (-6.62, 2.28)):
        m.lathe([(0.045, 0), (0.045, 0.006), (0.038, 0.009), (0, 0.009)], "sw_black", side(y, z), (-1, 0, 0), 24, 40)
    m.box(side(-6.53, 2.37), side(-6.44, 2.46, 0.025), "sw_white")
    m.lathe([(0.030, 0), (0.028, 0.022), (0, 0.022)], "sw_white", side(-6.485, 2.415, 0.025), (-1, 0, 0), 20, 40)
    # Room for the legs: its back wall, the wall on the right, and a foot rest that is the pedal of the vigilance device
    m.add([V(RIGHT + 0.02, -7.05, FLOOR), V(LEFT, -7.05, FLOOR), V(LEFT, -7.05, DESK), V(RIGHT + 0.02, -7.05, DESK)][::-1], "kick")
    m.box((-1.15, -7.02, FLOOR), (-0.20, -6.62, FLOOR + 0.05), "chequer")
    p = V(-0.64, -6.66, FLOOR + 0.060)
    pedal = k.part("pedal_sifa", cab.Matrix.Translation(tuple(p)))
    n = unit(V(0, 0.33, 1))
    d = unit(V(0, -1, 0.33))
    q = [p + V(s * 0.17, 0, 0) + d * w for s, w in ((-1, 0), (1, 0), (1, 0.24), (-1, 0.24))]
    hi = [a + n * 0.014 for a in q]
    pedal.add(hi if newell(np.array(hi))[2] > 0 else hi[::-1], "sw_steel")
    for i in range(4):
        j = (i + 1) % 4
        r = np.array([q[i], q[j], hi[j], hi[i]])
        pedal.add(r if newell(r) @ (r.mean(0) - sum(q + hi) / 8) > 0 else r[::-1], "sw_steel")
    for w in np.linspace(0.03, 0.21, 7):
        a = [p + V(s * 0.15, 0, 0) + d * (w + e) + n * 0.0165 for s, e in ((-1, 0), (1, 0), (1, 0.008), (-1, 0.008))]
        pedal.add(a if newell(np.array(a))[2] > 0 else a[::-1], "sw_soft")
    m.box((-1.02, -6.99, FLOOR), (-0.26, -6.95, FLOOR + 0.16), "sw_black")


def handset(k):
    """The receiver of the radio on the shelf, left of the driver."""
    m = k.base
    m.box((-0.06, -7.16, SHELF + 0.002), (0.17, -7.05, SHELF + 0.075), "sw_black", 0.008)
    for x in (-0.02, 0.13):
        m.cyl((x, -7.10, SHELF + 0.072), (x, -7.10, SHELF + 0.108), 0.026, "sw_soft", 14)
    m.tube([(-0.03, -7.10, SHELF + 0.112), (0.02, -7.10, SHELF + 0.126), (0.09, -7.10, SHELF + 0.126), (0.14, -7.10, SHELF + 0.112)], [0.018, 0.014, 0.014, 0.018], "sw_soft", 10)


def build():
    """Everything of one cab: what stands still, the parts as (name, shape, place), and the picture of the panels."""
    k = Kit()
    top(k)
    panel(k)
    pillar(k)
    below(k)
    handset(k)
    room.build(k)
    base, parts = k.finish()
    room.keep_inside(base)
    return base, parts, k.sheet, k.flat
