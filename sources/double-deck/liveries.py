"""Paints the liveries of both double-deck coaches: textures/paint.png for each of them, after the layout in textures.py.

blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles [id]

The railways are invented, and so are their names, signs and numbers. The colours remind of real ones, but no logo and no lettering is
copied. The writing is in Inter, the font that comes with Blender (SIL Open Font License). Dirt comes from the game: see `wear` in livery.json.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import nose
import sheet
from measures import *
from sheet import SCALE, View
from textures import COLUMN, FRONT_SCALE, FRONT_TOP, ROW, SIZE, WALL_SCALE, mask, regions

ROOF = 4.10  # above it the colour of the roof
WIDE_ROW = 3450
HALF = 13.6  # metres from the middle of a side to the end of its picture
# Where the columns of a half begin in the picture of the whole side: left front and rear, right front and rear
STARTS = 18, 3054, 3054, 78
# The edge of the hood of plastic beside the driver, as the joint in textures.py: z and y
HOOD = np.array([(0.985, -12.15), (1.02, -12.28), (1.12, -12.38), (1.25, -12.41), (1.60, -12.40), (1.95, -12.36), (2.30, -12.29), (2.42, -12.25), (2.53, -12.20), (2.66, -12.14),
                 (2.775, -12.07), (2.87, -12.00), (2.955, -11.92), (3.02, -11.84), (3.072, -11.75), (3.11, -11.66), (3.132, -11.56), (3.14, -11.46), (3.15, -10.97), (4.3, -10.97)])


def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


class Paint:
    """The whole texture, with the places on the vehicle for its pieces. Colours are sRGB."""

    def __init__(self, trailer, roof):
        self.trailer, self.image, self.pieces = trailer, np.ones((SIZE, SIZE, 3), np.float32) * rgb(roof), regions(trailer)

    def fill(self, field, colour, where=("left", "right", "front", "end")):
        """Colours where field(x, y, z) is above 0, with a smooth edge of one pixel. It may be any smooth function of the place."""
        for rows, columns, x, y, z, which in self.pieces:
            if which in where:
                f = np.broadcast_to(field(x, y, z), x.shape).astype(np.float32)
                gy, gx = np.gradient(f)
                cover = np.clip(f / np.maximum(np.hypot(gx, gy), 1e-9) + 0.5, 0, 1)[..., None]
                self.image[rows, columns] += (rgb(colour) - self.image[rows, columns]) * cover

    def sides(self, draw):
        """Writing is upright on both sides and may go over the middle. `draw` gets a view of the whole side with metres from the middle and
        above the rails (from 3.36 m on along the wall), and 1 for the left side, where the front is on the left, or -1 for the right one."""
        for right, k in ((0, 1), (1, -1)):
            whole = np.zeros((ROW, round(2 * HALF * WALL_SCALE), 3), np.float32)
            halves = [(4 + (2 * right + rear) * ROW, STARTS[2 * right + rear]) for rear in ((0, 1) if k > 0 else (1, 0))]
            middle = whole.shape[1] // 2
            for (row, start), (a, b) in zip(halves, ((0, middle), (middle, whole.shape[1]))):
                a, b = max(a, start), min(b, start + WIDE_ROW)
                whole[:, a:b] = self.image[row:row + ROW, a - start:b - start]
            picture = type("Side", (), {"image": whole})
            s = WALL_SCALE / SCALE
            draw(View(picture, HALF * WALL_SCALE, EDGE * WALL_SCALE, ((s, 0), (0, s))), k)
            for row, start in halves:
                self.image[row:row + ROW, :WIDE_ROW] = whole[:, start:start + WIDE_ROW]

    def nose(self, draw):
        """The front below the windscreen: metres from the middle, and above the lower edge of the hood."""
        if self.trailer:
            s = FRONT_SCALE / SCALE
            draw(View(self, COLUMN, 4 + (FRONT_TOP - nose.up_front(nose.CHIN)) * FRONT_SCALE, ((s, 0), (0, s))))


# ---- What all of them have

def box(y0, y1, z0, z1):
    return lambda x, y, z: np.minimum(np.minimum(y - y0, y1 - y), np.minimum(z - z0, z1 - z))


def doors(x, y, z):
    return box(*DOOR, *DOOR_Z)(x, np.abs(y), z)


def windscreen(p, colour):
    """The field around the windscreen, in the colour of the roof, which goes on above it."""
    if p.trailer:
        p.fill(lambda x, y, z: np.minimum(mask(x, z), -11.0 - y), colour, ("left", "right", "front"))


def check_digit(number):
    """The last figure of the number of a vehicle, by the rule of the UIC: every other figure counts twice."""
    s = 0
    for i, c in enumerate(reversed(number)):
        n = int(c) * (2 if i % 2 == 0 else 1)
        s += n // 10 + n % 10
    return str(-s % 10)


assert check_digit("50802681082") == "2" and check_digit("50808681062") == "1"  # as on two real ones


def data(p, number, series, keeper, colour):
    """Number, measures and weights along the sole. Mass, length, speed and brake weights are those in physics.json."""
    c = tuple(rgb(colour))
    n = number.replace(" ", "").replace("-", "")

    def draw(v, k):
        t = lambda s, u, z, size: v.text(s, u, z, size * 1.2, c, 0.5, bold=0.004)
        t(f"D-{keeper}  {number}-{check_digit(n)}  {series}", -2.60, 0.72, 0.085)
        t("52 t" if p.trailer else "50 t", -0.35, 0.72, 0.060)
        t("160 km/h", 0.28, 0.72, 0.060)
        t("27,27 m" if p.trailer else "26,80 m", 1.35, 0.735, 0.050)
        for a, u in ((180, 1.02), (0, 1.68)):
            v.arrow(u, 0.755, a, 0.22, 0.007, c, 0.04)
        for i, (kind, tons) in enumerate((("G", "50 t"), ("P", "67 t"), ("R", "87 t"))):
            u = 2.45 + 0.50 * i
            v.box(u, 0.745, 0.46, 0.085, c, 0.006)
            v.stroke([(u - 0.10, 0.703), (u - 0.10, 0.787)], 0.006, c)
            t(kind, u - 0.165, 0.722, 0.050)
            t(tons, u + 0.065, 0.722, 0.050)
        # Where it may be lifted
        for u in (-10.0, 10.0):
            v.fill([(u - 0.045, 1.005), (u + 0.045, 1.005), (u, 1.075)], c)

    p.sides(draw)


def second(v, colour):
    """The class, beside the doors."""
    for u in (-5.60, 5.60):
        v.text("2", u, 2.30, 0.33, colour, bold=0.010)


def wb(v, u, z, s, colour):
    """The sign of the invented railway WB as on its class 193: the letters between two slanting bars."""
    tris, _ = sheet._triangles("WB", 0.045)
    points = np.array(tris).reshape(-1, 2)
    low, h = points[:, 1].min() * s, np.ptp(points[:, 1]) * s
    v.text("WB", u, z - low, s, colour, bold=0.045)
    for a in (-1, 1):
        c = u + a * s * 0.98
        v.fill([(c - 0.20 * s, z), (c + 0.02 * s, z), (c + 0.20 * s, z + h), (c - 0.02 * s, z + h)], colour)


# ---- The liveries

def used(trailer):
    """The shop of WB for used trains: a red that the sun has bleached, with pieces that were painted again, and what it wants from you."""
    old, new, pale, sole, roof, white = "#b8302c", "#b0161c", "#cfd0cd", "#63696c", "#7c8285", tuple(rgb("#f1f0ec"))
    p = Paint(trailer, roof)
    p.fill(lambda x, y, z: ROOF - z, old)
    # Repairs: whole sheets and lids, others on each side
    p.fill(box(8.45, 10.90, 1.20, 3.02), new, ("left",))
    p.fill(box(-4.95, -2.85, 1.02, 2.10), new, ("left",))
    p.fill(box(11.22, 12.72, 1.10, 1.60), new, ("left",))
    p.fill(box(-10.70, -8.45, 1.20, 3.02), new, ("right",))
    p.fill(box(2.80, 4.20, 1.02, 2.10), new, ("right",))
    p.fill(box(9.60, 11.20, 3.20, 3.95), new, ("right",))
    # A line along the side, which ends at the hood of the driving trailer
    p.fill(box(-10.97 if trailer else -20, 20, 3.085, 3.155), pale, ("left", "right"))
    p.fill(lambda x, y, z: 1.09 - z, pale)
    p.fill(lambda x, y, z: 0.90 - z, sole)
    p.fill(doors, pale, ("left", "right"))
    windscreen(p, roof)

    def side(v, k):
        # The sign with the destination is in the middle, so each half of the sentence has one side of it.
        v.text("Miet oder", -2.95, 2.390, 0.90, white, bold=0.022)
        v.text("kauf mich!", 2.95, 2.390, 0.90, white, bold=0.022)
        v.text("Gut eingefahren, günstig abzugeben:", -2.95, 2.165, 0.205, white, bold=0.004)
        v.text("wb-gebrauchtzug.de", 2.95, 2.165, 0.250, white, bold=0.016)
        second(v, white)

    p.sides(side)
    p.nose(lambda v: wb(v, 0.0, 0.135, 0.17, white))
    data(p, "50 80 86-81 114" if trailer else "50 80 26-81 437", "DBpbzfa" if trailer else "DBpza", "WB", "#e6e6e2")
    return p


NAME = "Heidetakt"


def heath(trailer):
    """Yellow ends, a white field that hangs down between them like a bow, and blue for roof, doors and sole."""
    yellow, white, blue, heather, bell = "#efcf45", "#eceeec", "#22429a", "#9a4f97", tuple(rgb("#b883b6"))
    p = Paint(trailer, blue)
    p.fill(lambda x, y, z: ROOF - z, yellow)
    p.fill(lambda x, y, z: np.minimum(z - (2.115 + 2.0 * (np.abs(y) / 7.7) ** 2.5), ROOF - z), white, ("left", "right"))
    if trailer:
        p.fill(lambda x, y, z: np.minimum(np.interp(z, HOOD[:, 0], HOOD[:, 1]) - y, ROOF - z), white, ("left", "right"))
        p.fill(lambda x, y, z: ROOF - z, white, ("front",))
    p.fill(lambda x, y, z: 1.09 - z, blue)
    p.fill(doors, blue, ("left", "right"))
    windscreen(p, blue)
    ink, violet, light = tuple(rgb(blue)), tuple(rgb(heather)), tuple(rgb(white))

    def sprig(v, u, z, r):
        """The sign: a twig of heather in a disc."""
        v.disc(u, z, r, ink)
        t = np.linspace(0, 1, 13)
        stem = np.stack([u + r * (-0.22 + 0.42 * t ** 1.6), z + r * (-0.72 + 1.42 * t)], 1)
        v.stroke(stem, r * 0.075, light)
        for i in range(5):
            at = stem[3 + 2 * i]
            for s in (-1, 1):
                c = at + (s * r * (0.36 - 0.045 * i), r * 0.10)
                v.stroke([at - (0, r * 0.06), c], r * 0.05, light)
                v.disc(*c, r * (0.150 - 0.016 * i), bell)
        v.disc(*(stem[-1] + (0, r * 0.02)), r * 0.09, bell)

    def side(v, k):
        sprig(v, -4.05, 2.66, 0.36)
        v.text(NAME, -3.58, 2.49, 0.56, ink, 0.0, bold=0.018)
        v.text("Im Takt durch die Heide", 2.62, 2.640, 0.31, violet, bold=0.014)
        second(v, ink)

    p.sides(side)

    def front(v):
        sprig(v, -0.390, 0.175, 0.105)
        v.text(NAME, -0.250, 0.108, 0.205, ink, 0.0, bold=0.018)

    p.nose(front)
    data(p, "55 80 86-81 208" if trailer else "55 80 26-81 251", "DBpbzfa" if trailer else "DBpza", "HDT", "#eef0f2")
    return p


LIVERIES = {"wb-gebrauchtzug": used, "heidetakt": heath}
VEHICLES = {"double-deck-coach": False, "double-deck-driving-trailer": True}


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
    for vehicle, trailer in VEHICLES.items():
        for name, make in LIVERIES.items():
            if not wanted or name in wanted:
                save(make(trailer).image, os.path.join(folder, vehicle, "liveries", name, "textures", "paint.png"))
