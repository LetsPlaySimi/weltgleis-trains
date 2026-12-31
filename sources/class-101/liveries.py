"""Paints the liveries of the class 101: textures/paint.png for each of them, after the layout in textures.py.

blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles/class-101/liveries [id]

The railway is invented, and so are its sign and the numbers. The division of the colours follows real locomotives (see README.md), but no logo
and no lettering is copied, and the small trains on the anniversary locomotive are drawings of our own. The writing is in Inter, the font that comes
with Blender (SIL Open Font License).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import body
import sheet
from measures import *
from sheet import SCALE, View
from textures import COLUMN_FRONT, COLUMN_REAR, FRONT_SCALE, HIGHEST, MIDDLE, ROW_FRONT, ROW_LEFT, ROW_RIGHT, ROW_ROOF, SIDE_SCALE, SIZE

HEIGHT = 794  # rows of a side in the texture
WALL = WALL_TOP - 0.012  # upper edge of the smooth wall beside the machine room
FRAME, ROOF_GREY = "#707371", "#666b6e"
RED, PALE, BEIGE, WINE = "#c4161c", "#dfe1e0", "#d9bf8f", "#651a2b"


def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def tone(c):
    return tuple(float(k) for k in rgb(c))


WHITE = tone("#f4f4f2")


class Paint:
    """The whole texture, with the places on the locomotive for its pieces. Colours are sRGB. y is negative at cab 1, as in the model."""

    def __init__(self):
        self.image = np.ones((SIZE, SIZE, 3), np.float32) * rgb(ROOF_GREY)
        t = ((np.arange(SIZE) + 0.5 - MIDDLE) / SIDE_SCALE)[None].astype(np.float32)
        self.z = (HIGHEST - (np.arange(HEIGHT) + 0.5) / SIDE_SCALE)[:, None].astype(np.float32)
        # The left side has cab 1 on its left, the right side has it on its right.
        self.sides = [(self.image[row:row + HEIGHT], s * t, s, row) for row, s in ((ROW_LEFT, 1), (ROW_RIGHT, -1))]
        n = min(int(body.S_END * FRONT_SCALE) + 14, SIZE - ROW_FRONT)
        self.x = ((np.arange(1424) + 0.5 - 712) / FRONT_SCALE)[None].astype(np.float32)
        up = body.S_END - (np.arange(n) + 0.5) / FRONT_SCALE
        self.h = (np.interp(up, body._fl, body._fp[:, 1]) + np.minimum(up, 0))[:, None].astype(np.float32)
        self.ends = [(self.image[ROW_FRONT:ROW_FRONT + n, c - 712:c + 712], c) for c in (COLUMN_FRONT, COLUMN_REAR)]

    @staticmethod
    def fill(image, field, colour):
        """Colours where the field is above 0, with a smooth edge of one pixel. The field may be any smooth function of the place."""
        f = np.broadcast_to(field, image.shape[:2]).astype(np.float32)
        gy, gx = np.gradient(f)
        cover = np.clip(f / np.maximum(np.hypot(gx, gy), 1e-9) + 0.5, 0, 1)
        image += (rgb(colour) - image) * cover[..., None]

    def side(self, field, colour):
        """`field` gets y and z."""
        for image, y, *_ in self.sides:
            self.fill(image, field(y, self.z), colour)

    def front(self, field, colour, which=(0, 1)):
        """`field` gets the distance from the middle, to the right as one sees it, and the height."""
        for i in which:
            self.fill(self.ends[i][0], field(self.x, self.h), colour)

    def roof(self, field, colour):
        """The roofs of the cabs; `field` gets y."""
        y = ((np.arange(SIZE) + 0.5 - MIDDLE) / SIDE_SCALE)[None].astype(np.float32)
        self.fill(self.image[ROW_ROOF - 250:ROW_ROOF + 250], np.minimum(field(y), np.abs(y) + CAB_END), colour)

    def body(self, colour, field=lambda y: np.ones(1, np.float32), frame=SOLE):
        """The sides with the cabs, cheeks and aprons. `frame`: below it the vehicle is grey, except the aprons."""
        above = lambda y, z: np.maximum(np.abs(y) + CAB_END, WALL - z)
        low = lambda y, z: np.maximum(np.abs(y) + APRON_END - 0.004, z - frame)
        self.side(lambda y, z: np.minimum(np.minimum(above(y, z), low(y, z)), field(y)), colour)
        self.roof(field, colour)

    def both_sides(self, draw):
        """Writing is upright on both sides, so it is not mirrored. `draw` gets a view with metres from the middle to the right and above the
        rails, and the factor that makes the y of the model out of a place to the right."""
        k = SIDE_SCALE / SCALE
        for _, _, s, row in self.sides:
            draw(View(self, MIDDLE, row + HIGHEST * SIDE_SCALE, ((k, 0), (0, k))), s)

    def on_front(self, z, draw, which=(0, 1)):
        """`draw` gets a view with metres to the right, and upwards from the height z along the sheet."""
        k = FRONT_SCALE / SCALE
        for i in which:
            draw(View(self, self.ends[i][1], ROW_FRONT + (body.S_END - body.s_of(z)) * FRONT_SCALE, ((k, 0), (0, k))))


# ---- Writing that all of them have

def check_digit(number):
    """The last figure of the number of a vehicle, by the rule of the UIC: every other figure counts twice."""
    s = 0
    for i, c in enumerate(reversed(number)):
        n = int(c) * (2 if i % 2 == 0 else 1)
        s += n // 10 + n % 10
    return str(-s % 10)


def data(p, series, ink="#d3d5d4", foot="#d3d5d4"):
    """Number, measures and weights on the frame. Mass, length, speed and brake weights are those in physics.json. `foot`: on the skirt."""
    pale, digit = tone(ink), check_digit(f"91806101{series}")

    def draw(v, s):
        t = lambda text, u, z, size, align=0.5: v.text(text, u, z, size * 1.2, pale, align, bold=0.006)
        t(f"91 80 6101 {series}-{digit}  D-WB", 0.0, 1.265, 0.092)
        t("84 t", -4.95, 1.325, 0.056)
        t("220 km/h", -4.95, 1.235, 0.056)
        t("19,10 m", -3.95, 1.325, 0.056)
        v.arrow(-4.17, 1.262, 180, 0.30, 0.008, pale, 0.042)
        v.arrow(-3.73, 1.262, 0, 0.30, 0.008, pale, 0.042)
        for i, (kind, tons) in enumerate((("G", "70 t"), ("P", "84 t"), ("R", "120 t"))):
            z = 1.375 - 0.075 * i
            v.box(4.55, z, 0.42, 0.068, pale, 0.006)
            v.stroke([(4.45, z - 0.034), (4.45, z + 0.034)], 0.006, pale)
            t(kind, 4.395, z - 0.020, 0.050)
            t(tons, 4.605, z - 0.020, 0.050)
        t("15 kV 16,7 Hz", 3.45, 1.280, 0.056)
        # The number of each cab beside its door, on the frame
        for end in (-1, 1):
            v.text("1" if end * s < 0 else "2", end * 7.30, 1.245, 0.150, pale, bold=0.010)
        # Where it may be lifted
        for u in (-8.04, -2.86, 2.86, 8.04):
            v.fill([(u - 0.030, 1.120), (u + 0.030, 1.120), (u, 1.170)], tone("#d8b400"))
        # High voltage, on the aprons
        for u in (-8.52, 8.52):
            tri = lambda r: [(u + r * np.cos(a), 0.760 + r * np.sin(a)) for a in np.radians((90, 210, 330))]
            v.fill(tri(0.072), (0.05, 0.05, 0.05))
            v.fill(tri(0.056), tone("#f2bd12"))
            v.stroke([(u + 0.006, 0.788), (u - 0.010, 0.760), (u + 0.008, 0.760), (u - 0.005, 0.734)], 0.008, (0.05, 0.05, 0.05))
        # Lines on the skirt where the sheets are held
        for u in (-4.6, -0.7, 0.7, 4.6):
            v.box(u, 0.985, 0.05, 0.030, tone(foot))

    p.both_sides(draw)


def number(p, series, colour, which=(0, 1), z=1.590):
    digit = check_digit(f"91806101{series}")
    p.on_front(z, lambda v: v.text(f"101 {series}-{digit}", 0.0, 0.0, 0.125, colour, bold=0.010), which)


def broad(v, s, u, z, size, colour, align=0.5, lean=0.0, bold=0.030):
    """Bold writing in the font built into Blender: letters of Inter get holes when they are made this bold."""
    inter = sheet.font.pop("name")
    v.text(s, u, z, size, colour, align, bold=bold, lean=lean)
    sheet.font["name"] = inter


def sign(v, u, z, s, colour):
    """The sign of the WB, the same as on the class 193: the letters between two slanting bars."""
    tris, _ = sheet._triangles("WB", 0.045)
    points = np.array(tris).reshape(-1, 2)
    low, h = points[:, 1].min() * s, np.ptp(points[:, 1]) * s
    v.text("WB", u, z - low, s, colour, bold=0.045)
    for a in (-1, 1):
        c = u + a * s * 0.98
        v.fill([(c - 0.20 * s, z), (c + 0.02 * s, z), (c + 0.20 * s, z + h), (c - 0.02 * s, z + h)], colour)


# ---- The liveries

def traffic_red():
    """All red above a grey frame, with a light bar on each side of the sign at the front."""
    p = Paint()
    p.side(lambda y, z: SOLE - z, FRAME)
    p.body(RED)
    p.front(lambda x, z: np.ones(1), RED)
    p.front(lambda x, z: np.minimum(np.minimum(np.abs(x) - 0.330, 0.985 - np.abs(x)), np.minimum(z - 1.905, 2.115 - z)), "#e4e5e3")
    p.both_sides(lambda v, s: sign(v, 0.0, 1.98, 0.72, WHITE))
    p.on_front(1.925, lambda v: sign(v, 0.0, 0.0, 0.225, WHITE))
    data(p, "163")
    number(p, "163", WHITE)
    return p


def intercity():
    """Light grey with a red stripe low on the sides, as the coaches. Only the skirt is dark, and it goes on over the aprons."""
    p = Paint()
    p.body(PALE, frame=0.0)
    p.side(lambda y, z: SKIRT_TOP + 0.003 - z, FRAME)
    # The stripe ends at the edge to the slanted cheek.
    edge = lambda z: -np.interp(z, *zip(*[(q[1], q[0]) for q in body.side_line()])).astype(np.float32)
    p.side(lambda y, z: np.minimum(np.minimum(z - 1.475, 1.735 - z), edge(z) - np.abs(y)), RED)
    p.front(lambda x, z: np.ones(1), PALE)
    red, ink = tone(RED), "#5b6064"
    p.both_sides(lambda v, s: sign(v, 0.0, 2.12, 0.62, red))
    p.on_front(1.925, lambda v: sign(v, 0.0, 0.0, 0.225, red))
    data(p, "171", ink=ink)
    number(p, "171", tone(ink))
    return p


def anniversary():
    """55 years: the end with cab 2 in the beige and wine of 1971, the other one in light grey with the red stripe of today."""
    p = Paint()
    old = lambda y: y
    new = lambda y: -y
    p.side(lambda y, z: SOLE - z, FRAME)
    p.body(PALE, new)
    p.body(BEIGE, old)
    wine = lambda y, z: np.maximum(np.abs(y) + APRON_END - 0.004, z - SOLE)
    p.side(lambda y, z: np.minimum(np.minimum(1.840 - z, wine(y, z)), y), WINE)
    p.side(lambda y, z: np.minimum(np.minimum(z - 1.905, 1.935 - z), y), WINE)
    edge = lambda z: -np.interp(z, *zip(*[(q[1], q[0]) for q in body.side_line()])).astype(np.float32)
    p.side(lambda y, z: np.minimum(np.minimum(np.minimum(z - 1.700, 1.940 - z), edge(z) - np.abs(y)), -y), RED)
    # The round field in the middle, cut off by the roof, with a light rim
    disc = lambda r: lambda y, z: np.minimum(np.minimum(r - np.hypot(y, z - 3.03), WALL - z), z - SOLE)
    p.side(disc(1.590), BEIGE)
    p.side(disc(1.555), WINE)
    p.front(lambda x, z: np.ones(1), PALE, (0,))
    p.front(lambda x, z: np.ones(1), BEIGE, (1,))
    p.front(lambda x, z: 1.840 - z, WINE, (1,))
    p.front(lambda x, z: np.minimum(z - 1.905, 1.935 - z), WINE, (1,))
    cream = tone("#ecd9ae")

    def writing(v, s):
        broad(v, "55", -0.52, 2.42, 0.98, cream, lean=0.12)
        broad(v, "Jahre", 0.66, 2.42, 0.46, cream, lean=0.12, bold=0.014)
        broad(v, "IC", 0.36, 1.78, 0.68, cream, lean=0.12)
        # Three trains of then and three of today, each looking to its own end
        for kinds, end in ((THEN, 1), (TODAY, -1)):
            for i in (2, 1, 0):
                little_train(v, end * s * (4.90 - 1.02 * i), 2.16, 1.0, end * s, kinds[i])
        sign(v, -s * 7.62, 2.10, 0.17, tone(RED))

    p.both_sides(writing)
    p.on_front(2.010, lambda v: sign(v, 0.0, 0.0, 0.215, tone(RED)), (0,))
    p.on_front(2.010, lambda v: sign(v, 0.0, 0.0, 0.215, tone(WINE)), (1,))
    data(p, "155")
    number(p, "155", tone("#5b6064"), (0,))
    number(p, "155", cream, (1,))
    return p


# ---- The small trains on the anniversary locomotive. They are drawings of our own of kinds of trains, not of certain photos or signs.

BLACK, GLASS = "#17191c", "#2a3138"
THEN = [
    dict(body=BEIGE, low=WINE, step=0.34, roof="#8d8f90", top=0.80, nose="round", screen=[(0.07, 0.50), (0.93, 0.50), (0.86, 0.72), (0.14, 0.72)], post=True, lamps=[(0.18, 0.24), (0.82, 0.24), (0.5, 0.82)], grille=True),
    dict(body="#a3202c", low="#a3202c", step=0.0, roof="#6d7276", top=0.80, nose="box", screen=[(0.08, 0.52), (0.92, 0.52), (0.88, 0.78), (0.12, 0.78)], post=True, lamps=[(0.18, 0.20), (0.82, 0.20), (0.5, 0.88)], bar=(0.30, 0.40)),
    dict(body=RED, low=RED, step=0.0, roof="#8b9094", top=0.80, nose="slant", screen=[(0.05, 0.50), (0.95, 0.50), (0.88, 0.80), (0.12, 0.80)], post=True, lamps=[(0.16, 0.18), (0.84, 0.18), (0.5, 0.45)], bar=(0.28, 0.37)),
]
TODAY = [
    dict(body="#e6e8e7", low="#e6e8e7", step=0.0, roof="#a4a9ac", top=0.80, nose="round", screen=[(0.12, 0.46), (0.88, 0.46), (0.76, 0.80), (0.24, 0.80)], lamps=[(0.16, 0.22), (0.84, 0.22)], stripe=(0.27, 0.36), windows=[(0.48, 0.66)]),
    dict(body="#e6e8e7", low="#e6e8e7", step=0.0, roof="#a4a9ac", top=0.94, nose="slant", screen=[(0.10, 0.44), (0.90, 0.44), (0.80, 0.80), (0.20, 0.80)], lamps=[(0.14, 0.20), (0.86, 0.20), (0.5, 0.88)], stripe=(0.40, 0.47), windows=[(0.20, 0.34), (0.58, 0.74)]),
    dict(body="#e6e8e7", low="#e6e8e7", step=0.0, roof="#a4a9ac", top=0.94, nose="box", screen=[(0.04, 0.38), (0.96, 0.38), (0.92, 0.90), (0.08, 0.90)], lamps=[(0.12, 0.24), (0.88, 0.24)], stripe=(0.13, 0.20), windows=[(0.24, 0.38), (0.58, 0.74)]),
]


def little_train(v, u, z, size, to, k):
    """A train seen from ahead and beside it, with its front towards `to` (-1 left, 1 right). (u, z) is below its front edge."""
    top, wide = k["top"], 0.46
    lean = {"round": 0.06, "slant": 0.08, "box": 0.015}[k["nose"]]
    at = lambda a, b: (u + to * a * size, z + b * size)
    # The front goes from a = 0 (its outer edge) back to -wide; the side from there further back, getting smaller.
    face = lambda s, h: at(0.0 - wide * s - lean * h * (1 - 0.5 * s) - 0.0, 0.10 * (1 - h) * 0 + h * top * (1.0 - 0.02 * abs(2 * s - 1)) + 0.03 * (1 - s) * (1 - 2 * h))
    far, small = 1.02, 0.66
    side = lambda t, h: at(-wide - lean * h * 0.5 - (far - wide - lean * h * 0.5) * t, (h * top - 0.03 * 0) * (1 - (1 - small) * t) + 0.20 * t * top)
    quad = lambda f, a, b, c, d, colour: v.fill([f(a, b), f(c, b), f(c, d), f(a, d)], tone(colour) if isinstance(colour, str) else colour)
    shade = lambda c, f: tuple(float(q) for q in np.clip(rgb(c) * f, 0, 1))
    # Shadow on the ground, bogies, and the dark below the side
    v.fill([at(0.02, -0.035), at(-wide, -0.055), at(-far, 0.125), at(-far, 0.17), at(0.0, 0.03)], (0.30, 0.27, 0.24))
    quad(side, 0, -0.045, 1, 0.10, BLACK)
    # Side
    quad(side, 0, 0.05, 1, 0.94, shade(k["body"], 0.86))
    if k["step"]:
        quad(side, 0, 0.05, 1, k["step"], shade(k["low"], 0.86))
    quad(side, 0, 0.90, 1, 1.0, shade(k["roof"], 0.95))
    if "stripe" in k:
        quad(side, 0, k["stripe"][0], 1, k["stripe"][1], shade(RED, 0.92))
    for low, high in k.get("windows", []):
        for i in range(6):
            a = 0.14 + 0.86 * (i / 6) ** 0.86
            quad(side, a, low, a + 0.105 * (1 - 0.35 * i / 6), high, GLASS)
    if "windows" not in k:
        quad(side, 0.05, 0.55, 0.16, 0.78, GLASS)
        for i in range(4):
            quad(side, 0.34 + 0.15 * i, 0.60, 0.44 + 0.15 * i, 0.76, shade(k["body"], 0.55))
        # Its current collector
        v.stroke([side(0.34, 1.0), side(0.50, 1.18), side(0.38, 1.30)], 0.014 * size, (0.13, 0.13, 0.14))
        v.stroke([side(0.30, 1.30), side(0.47, 1.30)], 0.018 * size, (0.13, 0.13, 0.14))
    # Front, with rounded corners for the round ones
    c = {"round": 0.16, "slant": 0.05, "box": 0.04}[k["nose"]]
    line = [(0.0, 0.05), (1.0, 0.05), (1.0, 1 - c), (1 - 0.35 * c, 1 - 0.3 * c), (1 - 1.1 * c, 1.0), (1.1 * c, 1.0), (0.35 * c, 1 - 0.3 * c), (0.0, 1 - c)]
    v.fill([face(*q) for q in line], tone(k["body"]))
    if k["step"]:
        quad(face, 0.0, 0.05, 1.0, k["step"], k["low"])
    if "stripe" in k:
        quad(face, 0.0, k["stripe"][0], 1.0, k["stripe"][1], RED)
    if "bar" in k:
        for a in (0.08, 0.62):
            quad(face, a, k["bar"][0], a + 0.30, k["bar"][1], "#e9eae8")
    if k.get("grille"):
        for i in range(3):
            quad(face, 0.30, 0.125 + 0.05 * i, 0.70, 0.150 + 0.05 * i, shade(WINE, 0.45))
    v.fill([face(*q) for q in k["screen"]], tone(GLASS))
    (a0, b0), (a1, _), (a2, b2), (a3, _) = k["screen"]
    v.fill([face(a0 + 0.05, b0 + 0.05), face(a0 + 0.22, b0 + 0.05), face(a3 + 0.16, b2 - 0.04), face(a3 + 0.05, b2 - 0.04)], (0.33, 0.39, 0.44))
    if k.get("post"):
        v.stroke([face(0.5, b0), face(0.5, b2)], 0.016 * size, tone(k["body"]))
    for a, b in k["lamps"]:
        v.disc(*face(a, b), 0.030 * size, (0.12, 0.12, 0.13))
        v.disc(*face(a, b), 0.021 * size, (1.0, 0.97, 0.84))
    # Buffers and the plough
    quad(face, 0.06, -0.045, 0.94, 0.055, BLACK)
    for a in (0.17, 0.83):
        v.disc(*face(a, 0.045), 0.030 * size, (0.33, 0.34, 0.35))
    v.stroke([face(1.0, 0.05), face(1.0, 1 - c)], 0.007 * size, shade(k["body"], 0.70))


LIVERIES = {"wb-traffic-red": traffic_red, "wb-intercity": intercity, "wb-55-years-ic": anniversary}


def save(image, path):
    a = np.ones((SIZE, SIZE, 4), np.float32)
    a[..., :3] = np.clip(image[::-1], 0, 1)
    i = bpy.data.images.new("paint", SIZE, SIZE, alpha=False)
    i.pixels.foreach_set(a.ravel())
    os.makedirs(os.path.dirname(path), exist_ok=True)
    i.filepath_raw, i.file_format = path, "PNG"
    i.save()
    bpy.data.images.remove(i)
    print("SAVED", path, round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    folder, *wanted = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sheet.font["name"] = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource("DATAFILES"), "fonts", "Inter.woff2"))
    print("FONT", sheet.font["name"].name)
    for name, make in LIVERIES.items():
        if not wanted or name in wanted:
            save(make().image, os.path.join(folder, name, "textures", "paint.png"))
