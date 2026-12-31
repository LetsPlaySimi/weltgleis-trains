"""Paints the liveries of the class 101: textures/paint.png for each of them, after the layout in textures.py.

blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles/class-101/liveries [id]

The railway is invented, and so are its sign and the numbers. The division of the colours follows real locomotives (see README.md), but no logo
and no lettering is copied, and the small trains on the anniversary locomotive are drawn from models of our own, see small-trains/. The writing is in Inter, the font that comes
with Blender (SIL Open Font License).
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "small-trains")]
import bpy
import numpy as np
import body
import frame as small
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
    p.side(lambda y, z: np.minimum(np.minimum(z - 1.905, 1.935 - z), y - 7.12), WINE)  # only as far as the door
    edge = lambda z: -np.interp(z, *zip(*[(q[1], q[0]) for q in body.side_line()])).astype(np.float32)
    p.side(lambda y, z: np.minimum(np.minimum(np.minimum(z - 1.772, 2.020 - z), edge(z) - np.abs(y)), -y), RED)
    small_trains(p)
    # The round field in the middle, cut off by the roof, with a light rim. It covers the tails of the inner trains.
    disc = lambda r: lambda y, z: np.minimum(np.minimum(r - np.hypot(y, z - 3.03), WALL - z), z - SOLE)
    p.side(lambda y, z: np.minimum(disc(1.895)(y, z), y), BEIGE)
    p.side(lambda y, z: np.minimum(disc(1.895)(y, z), -y), PALE)
    p.side(disc(1.865), WINE)
    p.front(lambda x, z: np.ones(1), PALE, (0,))
    p.front(lambda x, z: np.ones(1), BEIGE, (1,))
    p.front(lambda x, z: 1.840 - z, WINE, (1,))
    p.front(lambda x, z: np.minimum(z - 1.905, 1.935 - z), WINE, (1,))
    cream = tone("#ecd9ae")

    def writing(v, s):
        broad(v, "55", -0.75, 2.24, 1.27, cream, lean=0.12)
        broad(v, "Jahre", 0.88, 2.42, 0.48, cream, lean=0.12, bold=0.014)
        broad(v, "IC", 0.40, 1.68, 0.66, cream, lean=0.12)
        sign(v, -s * 7.62, 2.10, 0.17, tone(RED))

    p.both_sides(writing)
    p.on_front(2.010, lambda v: sign(v, 0.0, 0.0, 0.215, tone(RED)), (0,))
    p.on_front(2.010, lambda v: sign(v, 0.0, 0.0, 0.215, tone(WINE)), (1,))
    data(p, "155")
    number(p, "155", tone("#5b6064"), (0,))
    number(p, "155", cream, (1,))
    return p


def small_trains(p):
    """The six trains, drawn from 3D models by the scripts in small-trains/, whose pictures are in small-trains/pictures. The train of the middle covers the
    tail of the outer one, and the inner one that of the middle."""
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "small-trains", "pictures")
    for image, _, s, row in p.sides:
        for name in ("class_103", "class_120", "class_101", "ic2_kiss", "ic2_trailer", "ic_trailer"):
            u0, z0, u1, z1 = small.WINDOWS[name]
            i = bpy.data.images.load(os.path.join(folder, f"{name}-{'left' if s > 0 else 'right'}.png"))
            w, h = i.size
            a = np.empty(w * h * 4, np.float32)
            i.pixels.foreach_get(a)
            a = a.reshape(h, w, 4)[::-1]
            bpy.data.images.remove(i)
            if s > 0:
                u0, u1 = -u1, -u0
            # Every pixel of the texture is the mean of 4 x 4 places in the picture.
            n = 4
            x0, x1 = math.ceil(MIDDLE + u0 * SIDE_SCALE), math.floor(MIDDLE + u1 * SIDE_SCALE)
            y0, y1 = math.ceil((HIGHEST - z1) * SIDE_SCALE), math.floor((HIGHEST - z0) * SIDE_SCALE)
            x = ((np.arange(x0 * n, x1 * n) + 0.5) / n - MIDDLE) / SIDE_SCALE - u0
            y = z1 - HIGHEST + (np.arange(y0 * n, y1 * n) + 0.5) / n / SIDE_SCALE
            b = a[np.clip(y * small.SCALE, 0, h - 1).astype(int)][:, np.clip(x * small.SCALE, 0, w - 1).astype(int)]
            b[..., :3] *= b[..., 3:]
            b = b.reshape(y1 - y0, n, x1 - x0, n, 4).mean((1, 3))
            here = image[y0:y1, x0:x1]
            here += b[..., :3] - here * b[..., 3:]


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
