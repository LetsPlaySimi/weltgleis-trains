"""The liveries: combinations of the frame's owner and of containers. All companies and owner codes are invented.

A web search on 2027-01-01 found no shipping line called Halvorra, Solmarin or Nordkai, and the codes HVO, SLN, NKA, GXT, ZXL and TKO are not
in the register of the BIC of 2018. Trademarks were not checked.
"""
import math
import numpy as np
import sheet
import writing
from writing import BLACK, WHITE, YELLOW
from containers import ACCENT, DARK, FRAME, LONG, SHORT, TANK

RED, SLATE, GREY = "#c4161c", "#34506b", "#8b9196"  # WB Cargo, Railvanta, Wagenkontor Nord
TEAL, SAND, WINE, BROWN, BLUE, STONE, GREEN = "#0e7378", "#d6c69c", "#7c1c33", "#70392a", "#234a80", "#a3a69f", "#4c6b3a"
HOLE = (0.03, 0.03, 0.03)


def code_digit(code):
    """Check digit by ISO 6346 for "HVOU 412093": letters count from 10 without the multiples of 11, places 1, 2, 4, 8 ..."""
    letters, n = {}, 10
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        n += n % 11 == 0
        letters[c] = n
        n += 1
    signs = code.replace(" ", "")
    if len(signs) != 10:
        raise ValueError(code)
    rest = sum((letters[c] if c.isalpha() else int(c)) * 2 ** i for i, c in enumerate(signs)) % 11
    if rest == 10:
        raise ValueError(f"{code}: numbers with the remainder 10 should not be used")
    return rest


# ---- Signs of the invented companies. s is their height.

def railvanta(v, u, z, s, colour):
    """Two arrows that run into each other."""
    for a, k in ((0.0, 1), (0.42, 1)):
        x = u + (a - 0.55) * s
        v.fill([(x, z), (x + 0.28 * s, z), (x + 0.68 * s, z + s / 2), (x + 0.40 * s, z + s / 2)], colour)
        v.fill([(x, z + s), (x + 0.40 * s, z + s / 2), (x + 0.68 * s, z + s / 2), (x + 0.28 * s, z + s)], colour)


def wagenkontor(v, u, z, s, colour):
    """A roof over two wheels."""
    v.fill([(u - 0.75 * s, z + 0.55 * s), (u + 0.75 * s, z + 0.55 * s), (u, z + s)], colour)
    v.box(u, z + 0.42 * s, 1.1 * s, 0.10 * s, colour)
    for a in (-1, 1):
        v.disc(u + a * 0.36 * s, z + 0.16 * s, 0.16 * s, colour)


def tankoro(v, u, z, s, colour):
    """A drop in a ring."""
    v.ring(u, z + s / 2, s * 0.46, s * 0.08, colour)
    v.disc(u, z + 0.40 * s, 0.17 * s, colour)
    v.fill([(u - 0.155 * s, z + 0.47 * s), (u + 0.155 * s, z + 0.47 * s), (u, z + 0.80 * s)], colour)


def halvorra(v, u, z, s, colour):
    """Three sails, each higher than the one before."""
    for i, h in enumerate((0.55, 0.78, 1.0)):
        x = u + (i - 1.5) * 0.42 * s
        v.fill([(x, z), (x + 0.36 * s, z), (x + 0.36 * s, z + h * s)], colour)


def solmarin(v, u, z, s, colour):
    """Half a sun above two lines of water."""
    a = np.linspace(0, math.pi, 25)
    v.fill([(u + 0.34 * s * math.cos(t), z + 0.34 * s + 0.34 * s * math.sin(t)) for t in a], colour)
    for t in np.linspace(0, math.pi, 7):
        c, d = math.cos(t), math.sin(t)
        v.stroke([(u + 0.43 * s * c, z + (0.34 + 0.43 * d) * s), (u + 0.62 * s * c, z + (0.34 + 0.62 * d) * s)], 0.07 * s, colour)
    v.box(u, z + 0.22 * s, 1.24 * s, 0.08 * s, colour)
    v.box(u, z + 0.05 * s, 0.84 * s, 0.08 * s, colour)


def nordkai(v, u, z, s, colour):
    """A needle that points north, one half of it open, above the edge of a quay."""
    top, low = (u, z + s), (u, z + 0.32 * s)
    v.fill([low, (u - 0.36 * s, z + 0.18 * s), top], colour)
    v.stroke([low, (u + 0.33 * s, z + 0.20 * s), (u, z + 0.94 * s)], 0.05 * s, colour, closed=True)
    v.box(u, z + 0.05 * s, 1.0 * s, 0.09 * s, colour)


LINES = {"HALVORRA": ("HVOU", TEAL, WHITE, halvorra), "SOLMARIN": ("SLNU", SAND, (0.50, 0.17, 0.09), solmarin), "NORDKAI": ("NKAU", WINE, (0.93, 0.89, 0.80), nordkai)}


# ---- The wagon

def frame(colour, owner, number, sign, tare=19500, hand_brake=22):
    """The whole texture in the colour of the frame, and everything that is written on it."""
    from liveries import Paint, inside
    from wagon import LAYOUT
    p = Paint(LAYOUT, colour)
    ink = WHITE if np.mean([int(colour[i:i + 2], 16) for i in (1, 3, 5)]) < 130 else BLACK
    p.fill("swatch", inside(DARK, 0, DARK + 1, 1), (0.30, 0.31, 0.32))
    for side in ("left", "right"):
        v = p.view(f"web_{side}")
        # Between the folding pins, which hang in front of the web
        writing.number(v, -2.74, 1.08, owner, number, "Sgns", ink, 0.100)
        writing.revision(v, -2.74, 0.60, ink, 0.052)
        # Limits for 100 km/h (S), and for 120 km/h with at most 80 t: an estimate
        t = tare / 1000
        writing.load_table(v, -1.50, 1.08, (("S", tuple(x - t for x in (64, 72, 82, 90))), ("120", tuple(x - t for x in (64, 72, 80, 80)))), ink, 0.062)
        writing.tare(v, -0.74, 1.08, tare, hand_brake, ink, 0.075)
        v.box(-0.78, 0.66, 0.36, 0.24, WHITE)
        v.text("G", -0.93, 0.71, 0.07, BLACK)
        v.text("P", -0.63, 0.71, 0.07, BLACK)
        writing.span(v, -1.25, 0.43, 19.74, ink)
        sign(v, 0.90, 0.56, ink)
        # Plan of the containers that fit
        for i, row in enumerate((("20'", "20'", "20'"), ("40'", "20'"), ("30'", "30'"))):
            x, z = 1.80, 0.99 - i * 0.10
            for s in row:
                w = 0.96 * int(s[:2]) / 60
                writing.frame(v, x + 0.006, z + 0.085, w - 0.012, 0.085, ink, 0.007)
                v.text(s, x + w / 2, z + 0.018, 0.068, ink)
                x += w
        writing.brake(v, 1.80, 0.67, "KE-GP-A (K)", ink, 0.055)
        writing.span(v, 2.55, 0.66, 14.20, ink, inwards=True)
        v.text("LADEHÖHE 1155 mm", 1.80, 0.56, 0.060, ink, 0.0)
        v.text("ZAPFEN VOR DEM BELADEN PRÜFEN", 1.80, 0.47, 0.052, ink, 0.0)
        v.text("R 75 m", 1.80, 0.38, 0.052, ink, 0.0)
        w = p.view(side)
        for a in (-7.45, 7.45):
            writing.lifting(w, a, 0.97, ink, 0.07)
        for a in (-4.9, 4.9):
            w.text(number.split()[3] + "-" + writing.check_digit(number), a, 0.96, 0.11, ink, bold=0.005)
    return p


def wb(v, u, z, ink):
    writing.wb(v, u, z + 0.06, 0.42, ink)
    v.text("CARGO", u, z - 0.12, 0.13, ink, bold=0.02)


def rvt(v, u, z, ink):
    railvanta(v, u - 0.42, z + 0.02, 0.30, ink)
    v.text("Railvanta", u - 0.14, z + 0.10, 0.18, ink, 0.0, bold=0.015)


def wkn(v, u, z, ink):
    wagenkontor(v, u, z + 0.10, 0.30, ink)
    v.text("Wagenkontor Nord", u, z - 0.08, 0.125, ink, bold=0.01)


# ---- Containers

def castings(p, y0, y1, z0, z1, ends):
    """The holes in the corners. ends: the regions of the ends with their colour."""
    for side, k in (("cargo_left", 1), ("cargo_right", -1)):
        v = p.view(side)
        for y, d in ((y0, 1), (y1, -1)):
            for z in (z0 + 0.055, z1 - 0.060):
                u = k * (y + d * 0.09)
                v.box(u, z, 0.045, 0.050, HOLE)
                for a in (-1, 1):
                    v.disc(u + a * 0.020, z, 0.025, HOLE)
    for e in ends:
        v = p.view(e)
        for a in (-1, 1):
            for z in (z0 + 0.055, z1 - 0.060):
                v.box(a * 1.130, z, 0.040, 0.075, HOLE)
    for a in (-1, 1):
        v = p.view("roof")
        for y, d in ((y0, 1), (y1, -1)):
            v.box(y + d * 0.09, a * 1.130, 0.11, 0.055, HOLE)


def marks(v, right, top, code, size, ink, step=0.155):
    """Owner code, number and check digit, with the size code below; they end at `right`."""
    owner, number = code.split()
    h = step * 0.86
    v.text(f"{owner} {number}", right - h * 1.05, top - h * 0.75, h, ink, 1.0, bold=0.012)
    v.text(str(code_digit(code)), right - h * 0.45, top - h * 0.75, h, ink, bold=0.012)
    v.box(right - h * 0.45, top - h * 0.38, h * 0.85, h * 1.02, ink, line=0.010)
    v.text(size, right - h * 1.05, top - h * 2.05, h, ink, 1.0, bold=0.012)


def box(p, k, y0, y1, height, colour, code, size, name=None, ink=WHITE, sign=None, door=None, wall=None):
    """One container: k is its square in "swatch", `door` and `wall` the regions of its visible ends."""
    from liveries import inside
    z0, z1, length = 1.155, 1.155 + height, y1 - y0
    p.fill("swatch", inside(k, 0, k + 1, 1), colour)
    p.fill("roof", inside(y0 - 0.03, -1.3, y1 + 0.03, 1.3), colour)
    for side, s in (("cargo_left", 1), ("cargo_right", -1)):
        a, b = sorted((s * y0, s * y1))
        p.fill(side, inside(a - 0.03, 1.1, b + 0.03, 4.1), colour)
        v = p.view(side)
        marks(v, b - 0.35, z1 - 0.20, code, size, ink)
        if name:
            big = 0.98 if length > 8 else 0.62
            mid, base = (a + b) / 2, z0 + height * 0.36
            # The sign, a gap and the name, together in the middle
            width = sheet._triangles(name, 0.035)[1] * big
            left = mid - (width + 1.65 * big) / 2
            sign(v, left + 0.62 * big, base, big * 0.95, ink)
            v.text(name, left + 1.65 * big, base + big * 0.12, big, ink, 0.0, bold=0.035)
        else:
            v.text(code.split()[0][:3], a + 0.32, z1 - (0.90 if height > 2.8 else 0.62), 0.34, ink, 0.0, bold=0.03)
        # Plates: the approval and the owner
        v.box(a + 0.36, z0 + 0.55, 0.20, 0.13, (0.72, 0.73, 0.74))
        v.box(a + 0.60, z0 + 0.55, 0.17, 0.10, (0.72, 0.73, 0.74))
        if height > 2.8:
            for x in (a + 0.19, b - 0.53):
                writing.stripes(v, x, z1 - 0.058, x + 0.34, z1 - 0.008, 0.10)
            v.box(a + 0.42, z1 - 0.38, 0.30, 0.22, YELLOW)
            v.text("2,9 m", a + 0.42, z1 - 0.36, 0.080, BLACK, bold=0.02)
            v.text("9'6\"", a + 0.42, z1 - 0.46, 0.080, BLACK, bold=0.02)
        # Pockets for forklifts
        if length < 8:
            for x in (-1.025, 1.025):
                v.box((a + b) / 2 + x, z0 + 0.083, 0.36, 0.115, HOLE)
    v = p.view("roof")
    v.text(code, (y0 + y1) / 2, -0.10, 0.30, ink, bold=0.012)
    if door:
        p.fill(door, inside(-1.3, 1.1, 1.3, z1 + 0.03), colour)
        v = p.view(door)
        marks(v, 1.03, z1 - 0.22, code, size, ink, 0.105)
        gross, tare, volume = ((32500, 3900, "76,4") if height > 2.8 else (30480, 2250, "33,2"))
        for i, (a, n) in enumerate((("MAX.GROSS", gross), ("TARE", tare), ("NET", gross - tare))):
            z = z1 - 0.62 - i * 0.145
            v.text(a, 0.37, z, 0.044, ink, 0.0, bold=0.008)
            v.text(f"{n:,} KG".replace(",", "."), 0.795, z, 0.044, ink, 1.0, bold=0.008)
            v.text(f"{round(n * 2.20462, -1):,.0f} LB".replace(",", "."), 0.795, z - 0.055, 0.044, ink, 1.0, bold=0.008)
        v.text("CU.CAP.", 0.37, z1 - 1.06, 0.044, ink, 0.0, bold=0.008)
        v.text(f"{volume} CU.M", 0.795, z1 - 1.06, 0.044, ink, 1.0, bold=0.008)
        if name:
            sign(v, -0.58, z1 - 0.62, 0.36, ink)
            v.text(name, -0.58, z1 - 0.80, 0.125, ink, bold=0.03)
        v.box(-0.58, z0 + 0.62, 0.20, 0.13, (0.72, 0.73, 0.74))
    if wall:
        p.fill(wall, inside(-1.3, 1.1, 1.3, z1 + 0.03), colour)
        marks(p.view(wall), 1.0, z1 - 0.22, code, size, ink, 0.12)
    castings(p, y0, y1, z0, z1, [e for e in (door, wall) if e])


def line(name):
    code, colour, ink, sign = LINES[name]
    return code, dict(colour=colour, ink=ink, sign=sign, name=name)


def long(p, colour, code, **more):
    box(p, LONG, -9.161, 3.031, 2.896, colour, code, "45G1", door="end_front", **more)


def short(p, colour, code, **more):
    box(p, SHORT, 3.103, 9.161, 2.591, colour, code, "22G1", wall="end_rear", **more)


def halvorra_teal():
    p = frame(RED, "WBC", "31 80 4551 314", wb)
    code, look = line("HALVORRA")
    long(p, code=f"{code} 412093", **look)
    short(p, BROWN, "GXTU 260715")
    return p


def solmarin_sand():
    p = frame(SLATE, "RVT", "31 80 4552 027", rvt)
    code, look = line("SOLMARIN")
    long(p, code=f"{code} 730264", **look)
    code, look = line("HALVORRA")
    short(p, code=f"{code} 205518", **look)
    return p


def nordkai_wine():
    p = frame(GREY, "WKN", "31 80 4553 148", wkn)
    code, look = line("NORDKAI")
    long(p, code=f"{code} 518832", **look)
    short(p, BLUE, "ZXLU 308461")
    return p


def leasing_brown():
    p = frame(SLATE, "RVT", "31 80 4552 061", rvt)
    long(p, BROWN, "GXTU 644190")
    short(p, STONE, "ZXLU 117331", ink=BLACK)
    return p


def leasing_blue():
    p = frame(RED, "WBC", "31 80 4551 377", wb)
    long(p, BLUE, "ZXLU 820546")
    code, look = line("SOLMARIN")
    short(p, code=f"{code} 196403", **look)
    return p


def wb_red():
    return frame(RED, "WBC", "31 80 4551 209", wb)


def railvanta_blue():
    return frame(SLATE, "RVT", "31 80 4552 113", rvt)


def wagenkontor_grey():
    return frame(GREY, "WKN", "31 80 4553 086", wkn)


# ---- Tank containers

def tank(p, yc, code, colour, steel, ink, ends, hazard):
    from liveries import inside
    a, b, z0, z1 = yc - 3.029, yc + 3.029, 1.155, 1.155 + 2.591
    p.fill("swatch", inside(LONG, 0, LONG + 1, 1), steel)
    p.fill("roof", inside(a - 0.05, -1.3, b + 0.05, 1.3), colour)
    for side, s in (("cargo_left", 1), ("cargo_right", -1)):
        u0, u1 = sorted((s * a, s * b))
        p.fill(side, inside(u0 - 0.05, 1.1, u1 + 0.05, 4.1), colour)
        for u in (u0, u1 - 0.18):
            for z in (z0, z1 - 0.118):
                p.fill(side, inside(u - 0.01, z - 0.01, u + 0.19, z + 0.128), steel)
        v = p.view(side)
        marks(v, u1 - 0.62, z1 - 0.46, code, "22T6", ink, 0.13)
        m = (u0 + u1) / 2
        tankoro(v, m - 1.55, z0 + 0.98, 0.62, ink)
        v.text("TANKORO", m - 1.10, z0 + 1.13, 0.44, ink, 0.0, bold=0.03)
        if hazard:
            writing.hazard(v, m - 0.75, z0 + 0.72, *hazard)
            writing.danger_label(v, m - 0.20, z0 + 0.72, "3", 0.25)
        else:
            v.text("NUR FÜR LEBENSMITTEL", m, z0 + 0.72, 0.17, ink, bold=0.02)
        v.box(u1 - 0.95, z0 + 0.72, 0.24, 0.17, (0.72, 0.73, 0.74))
    for e in ends:
        p.fill(e, inside(-1.3, 1.1, 1.3, 4.1), colour)
        for x in (-1.22, 1.05):
            for z in (z0, z1 - 0.118):
                p.fill(e, inside(x - 0.02, z - 0.01, x + 0.19, z + 0.128), steel)
        v = p.view(e)
        marks(v, 0.55, z0 + 2.02, code, "22T6", ink, 0.11)
        tankoro(v, 0, z0 + 1.05, 0.50, ink)
        if hazard:
            writing.hazard(v, -0.02, z0 + 0.82, *hazard)
    for u in (a, b - 0.18):
        for x in (-1.22, 1.05):
            p.fill("roof", inside(u - 0.01, x - 0.02, u + 0.19, x + 0.19), steel)
    castings(p, a, b, z0, z1, ends)


def tankoro_white():
    p = frame(GREY, "WKN", "31 80 4553 211", wkn)
    for y, code, e in ((-6.132, "TKOU 300482", ("end_front", "inner_front")), (6.132, "TKOU 300519", ("inner_rear", "end_rear"))):
        tank(p, y, code, "#dcddd8", "#1f4f8a", (0.07, 0.20, 0.38), e, ("33", "1170"))
    return p


def tankoro_food():
    p = frame(RED, "WBC", "31 80 4551 422", wb)
    for y, code, e in ((-6.132, "TKOU 410236", ("end_front", "inner_front")), (6.132, "TKOU 410274", ("inner_rear", "end_rear"))):
        tank(p, y, code, "#b9bec1", "#3f6b4a", (0.10, 0.26, 0.16), e, None)
    return p


LOADED, EMPTY, TANKS = ("container-wagon",), ("container-wagon-empty",), ("container-wagon-tanks",)
LIVERIES = {
    "halvorra-teal": halvorra_teal, "solmarin-sand": solmarin_sand, "nordkai-wine": nordkai_wine, "leasing-brown": leasing_brown, "leasing-blue": leasing_blue,
    "wb-cargo-red": wb_red, "railvanta-blue": railvanta_blue, "wagenkontor-grey": wagenkontor_grey, "tankoro-white": tankoro_white, "tankoro-food": tankoro_food,
}
VEHICLES = {k: LOADED for k in ("halvorra-teal", "solmarin-sand", "nordkai-wine", "leasing-brown", "leasing-blue")}
VEHICLES |= {k: EMPTY for k in ("wb-cargo-red", "railvanta-blue", "wagenkontor-grey")} | {k: TANKS for k in ("tankoro-white", "tankoro-food")}
