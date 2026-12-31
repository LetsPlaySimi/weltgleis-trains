"""Paints the livery of the three Intercity 2 coaches: textures/paint.png for each of them, after the layout in textures.py.

blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles [id]

The railway WB is invented, and so are its sign, the numbers and the name of the driving trailer. White with a red stripe are the colours of
real long-distance trains; the course of the stripe was measured in two photos ([3] in measures.py), but no logo and no lettering is copied.
The writing is in Inter, the font that comes with Blender (SIL Open Font License). Dirt comes from the game: see `wear` in livery.json.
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
from textures import COLUMN, FRONT_SCALE, FRONT_TOP, ROW, SIZE, WALL_SCALE, grilles, mask, regions, seams

ROOF = 4.165  # above it the colour of the roof
WIDE_ROW = 3450
HALF = 13.6  # metres from the middle of a side to the end of its picture
# Where the columns of a half begin in the picture of the whole side: left front and rear, right front and rear
STARTS = 18, 3054, 3054, 78

# The red stripe on the driving trailer: the place along the wall, lower and upper edge. Before CORNER it is the way around the hood. [3]
CORNER = -12.375
STRIPE = np.array([(-14.30, 1.160, 1.230), (-13.80, 1.165, 1.236), (-13.44, 1.173, 1.252), (-13.36, 1.180, 1.267), (-13.19, 1.200, 1.297), (-13.03, 1.228, 1.341), (-12.87, 1.260, 1.386), (-12.70, 1.297, 1.433),
                   (-12.54, 1.340, 1.483), (-12.375, 1.394, 1.540), (-12.20, 1.451, 1.598), (-12.00, 1.516, 1.673), (-11.80, 1.586, 1.759), (-11.60, 1.661, 1.849), (-11.40, 1.741, 1.944),
                   (-11.20, 1.822, 2.040), (-11.00, 1.902, 2.137), (-10.80, 1.976, 2.225), (-10.60, 2.040, 2.294), (-10.40, 2.086, 2.341), (-10.20, 2.110, 2.362), (-10.00, 2.115, 2.367), (14.0, 2.115, 2.367)])
LOW, HIGH = STRIPE[-1, 1:]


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
        """The front below the windscreen: metres from the middle, and along the hood above the opening for the coupling."""
        if self.trailer:
            s = FRONT_SCALE / SCALE
            draw(View(self, COLUMN, 4 + (FRONT_TOP - nose.up_front(nose.CHIN)) * FRONT_SCALE, ((s, 0), (0, s))))


# ---- What all of them have

def check_digit(number):
    """The last figure of the number of a vehicle, by the rule of the UIC: every other figure counts twice."""
    s = 0
    for i, c in enumerate(reversed(number)):
        n = int(c) * (2 if i % 2 == 0 else 1)
        s += n // 10 + n % 10
    return str(-s % 10)


assert check_digit("50802681082") == "2" and check_digit("50808681062") == "1"  # as on two real ones

# Class, type, number, and what is in physics.json: mass, length, brake weights
VEHICLES = {
    "intercity-2-coach-first": ("1", "DApza", "50 80 16-81 293", "55 t", "26,80 m", (("G", "55 t"), ("P", "71 t"), ("R", "92 t"))),
    "intercity-2-coach-second": ("2", "DBpza", "50 80 26-81 738", "54 t", "26,80 m", (("G", "54 t"), ("P", "72 t"), ("R", "95 t"))),
    "intercity-2-driving-trailer": ("2", "DBpbzfa", "50 80 86-81 931", "58 t", "27,27 m", (("G", "55 t"), ("P", "74 t"), ("R", "98 t"))),
}
NAME = "Wolkenbrück"  # the invented town that the driving trailer is named after


def data(v, vehicle, colour):
    """Number, measures and weights on the grey edge below the windows."""
    _, kind, number, mass, length, weights = VEHICLES[vehicle]
    z = 0.615 if vehicle.endswith("trailer") else 0.675
    t = lambda s, u, dz, size, align=0.0: v.text(s, u, z + dz, size, colour, align, bold=0.006)
    t(f"D-WB  {number}-{check_digit(number.replace(' ', '').replace('-', ''))}  {kind}", -5.10, 0, 0.115)
    v.box(-2.02, z + 0.041, 0.36, 0.115, colour, 0.007)
    t("160", -2.02, 0.004, 0.100, 0.5)
    for i, (a, b) in enumerate(weights):
        u = -1.58 + 0.47 * i
        v.box(u, z + 0.041, 0.43, 0.115, colour, 0.006)
        t(f"{a} {b}", u, 0.010, 0.080, 0.5)
    t(mass, -0.20, 0.006, 0.095)
    t(length, 0.75, 0.006, 0.095)
    for a, u in ((180, 0.58), (0, 1.30)):
        v.arrow(u, z + 0.040, a, 0.22, 0.008, colour, 0.045)


def wb(v, u, z, s, colour):
    """The sign of the invented railway WB as on its class 193: the letters between two slanting bars."""
    tris, _ = sheet._triangles("WB", 0.045)
    points = np.array(tris).reshape(-1, 2)
    low, h = points[:, 1].min() * s, np.ptp(points[:, 1]) * s
    v.text("WB", u, z - low, s, colour, bold=0.045)
    for a in (-1, 1):
        c = u + a * s * 0.98
        v.fill([(c - 0.20 * s, z), (c + 0.02 * s, z), (c + 0.20 * s, z + h), (c - 0.02 * s, z + h)], colour)


def pictogram(v, u, z, s, what, blue="#1c2a55"):
    """A blue square with a white picture: a pram, a wheelchair, a bicycle, or a seat."""
    white = (0.94, 0.95, 0.95)
    v.box(u, z, s, s, tuple(rgb(blue)))
    q = v.at(u, z, 0.0, s)
    w = 0.055
    if what == "wheelchair":
        q.ring(-0.02, -0.12, 0.23, w, white, 100, 385)
        q.disc(-0.06, 0.33, 0.070, white)
        q.stroke([(-0.05, 0.22), (-0.03, 0.00), (0.16, 0.00), (0.26, -0.26), (0.34, -0.24)], 0.075, white)
        q.stroke([(-0.04, 0.11), (0.14, 0.11)], w, white)
    elif what == "bicycle":
        for a in (-0.24, 0.24):
            q.ring(a, -0.13, 0.155, 0.045, white)
        q.stroke([(-0.24, -0.13), (-0.10, 0.13), (0.15, 0.13), (0.00, -0.13)], 0.045, white, closed=True)
        q.stroke([(0.24, -0.13), (0.13, 0.22), (0.22, 0.24)], 0.045, white)
        q.stroke([(-0.17, 0.20), (-0.05, 0.20)], 0.050, white)
        q.stroke([(-0.10, 0.13), (-0.12, 0.20)], 0.040, white)
    elif what == "pram":
        a = np.radians(np.linspace(180, 360, 13))
        q.fill([(0.02 + 0.27 * np.cos(t), 0.03 + 0.25 * np.sin(t)) for t in a], white)
        a = np.radians(np.linspace(90, 180, 9))
        q.fill([(-0.01, 0.06)] + [(-0.01 + 0.24 * np.cos(t), 0.06 + 0.26 * np.sin(t)) for t in a], white)
        q.stroke([(0.28, 0.03), (0.37, 0.20)], w, white)
        for a in (-0.14, 0.17):
            q.disc(a, -0.31, 0.075, white)
    else:
        q.disc(-0.10, 0.31, 0.080, white)
        q.stroke([(-0.12, 0.18), (-0.09, -0.08), (0.15, -0.08), (0.17, -0.33)], 0.095, white)
        q.stroke([(-0.27, 0.14), (-0.22, -0.21), (0.05, -0.21)], 0.050, white)


SEATS = {True: ("11-34", "111-148"), False: ("41-68", "151-188")}  # below and above, at the front end and at the rear one


def board(v, u, number, signs, seats, ink):
    """The board beside a door: the class, what there is behind it, and the seats; higher up a small one for the upper floor. [3]"""
    v.box(u, 1.645, 0.285, 0.800, ink, 0.004)
    v.text(number, u, 1.728, 0.385, ink, bold=0.012)
    for z in (1.692, 1.352):
        v.box(u, z, 0.235, 0.005, ink)
    for i, what in enumerate(signs):
        pictogram(v, u + (i % 2 - 0.5) * 0.124, 1.612 - 0.128 * (i // 2), 0.110, what)
    v.text(seats[0], u + 0.115, 1.272, 0.062, ink, 1.0, bold=0.003)
    v.box(u, 2.705, 0.285, 0.430, ink, 0.004)
    pictogram(v, u - 0.062, 2.835, 0.110, "seat")
    v.box(u, 2.590, 0.235, 0.005, ink)
    v.text(seats[1], u + 0.115, 2.512, 0.062, ink, 1.0, bold=0.003)


def warning(v, u, z, r, black=(0.05, 0.05, 0.05)):
    """High voltage."""
    tri = lambda r: [(u + r * np.cos(a), z + r * np.sin(a)) for a in np.radians((90, 210, 330))]
    v.fill(tri(r), black)
    v.fill(tri(r * 0.78), tuple(rgb("#f0b414")))
    v.stroke([(u + r * 0.08, z + r * 0.42), (u - r * 0.14, z + r * 0.02), (u + r * 0.12, z + r * 0.02), (u - r * 0.06, z - r * 0.36)], r * 0.11, black)


# ---- The livery

def along(x, y, z, which):
    """The place along the wall, and going on around the hood."""
    if which != "front":
        return y
    return CORNER - (1 - np.interp(np.abs(x) / SIDE, nose._q, nose._arc)) * nose.ARC


def intercity(vehicle):
    """White with a red stripe between the windows. It bends down below the driver's window and ends at the opening for the coupling."""
    trailer = vehicle.endswith("trailer")
    white, red, grey, ink = "#e4e6e4", "#d5141b", "#474d4f", "#565e61"
    p = Paint(trailer, grey)
    p.fill(lambda x, y, z: ROOF - z, white, ("left", "right"))
    if trailer:
        p.fill(lambda x, y, z: ROOF - z, white, ("front",))
        for which in ("left", "right", "front"):
            def stripe(x, y, z):
                w = along(x, y, z, which)
                return np.minimum(z - np.interp(w, STRIPE[:, 0], STRIPE[:, 1]), np.interp(w, STRIPE[:, 0], STRIPE[:, 2]) - z)
            p.fill(stripe, red, (which,))
        p.fill(lambda x, y, z: np.minimum(mask(x, z), -11.0 - y), grey, ("left", "right", "front"))
    else:
        p.fill(lambda x, y, z: np.minimum(z - LOW, HIGH - z), red, ("left", "right"))
    p.fill(lambda x, y, z: (0.80 if trailer else 0.92) - z, grey, ("left", "right", "front"))
    pale, dark, colour, light = tuple(rgb(white)), tuple(rgb(ink)), tuple(rgb(red)), tuple(rgb("#dfe2e2"))
    number = VEHICLES[vehicle][0]
    place, door = (8.10, 6.675) if trailer else (7.93, 10.0)

    def side(v, k):
        # The sign is in a gap of the stripe: at the rear of the driving trailer, on the left of each side of the others
        u = k * place if trailer else -place
        v.box(u, (LOW + HIGH) / 2, 0.98, HIGH - LOW + 0.03, pale)
        wb(v, u, LOW + 0.025, 0.285, colour)
        for u in (-place, place):
            front = trailer and u * k < 0
            board(v, u, number, ("wheelchair", "bicycle", "pram") if front else ("seat", "pram"), SEATS[u * k < 0], dark)
        for u in (-door, door):
            wb(v, u - (0.36 if trailer else 0.50), 0.925 if trailer else 1.10, 0.105, colour)
        for u in (-11.70, 11.70) if not trailer else (-k * 11.75, k * 11.75):
            if trailer and u * k < 0:
                u = -k * 8.95
            v.fill([(u - 0.045, 1.085), (u, 1.030), (u + 0.045, 1.085)], dark)
            v.box(u, 1.098, 0.09, 0.012, dark)
        # On the lid at the corner of the wall
        for u in (k * 12.885,) if trailer else (-12.885, 12.885):
            v.disc(u, 1.110, 0.040, tuple(rgb("#e59a1c")))
        if k > 0:
            # The cupboards
            u = 12.00 if trailer else 12.18
            warning(v, u, 1.485, 0.060)
            v.text("440 V / 24 V", u + 0.50, 1.345, 0.075, dark, bold=0.004)
        if trailer:
            v.text(NAME, -k * 9.62, 1.235, 0.265, dark, bold=0.004)
        data(v, vehicle, light)

    p.sides(side)
    # The sign below the lid of the front
    p.nose(lambda v: wb(v, 0.0, nose.up_front(1.590), 0.225, light))
    if trailer:
        # The joints of the hood are dark rubber
        j = np.clip(seams(True, True) * 2, 0, 1)[..., None]
        p.image = p.image * (1 - j) + rgb("#1c1e1f") * j
    grilles(trailer, p.image)
    return p


LIVERIES = {"wb-intercity": intercity}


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
    for vehicle in VEHICLES:
        for name, make in LIVERIES.items():
            if not wanted or name in wanted:
                save(make(vehicle).image, os.path.join(folder, vehicle, "liveries", name, "textures", "paint.png"))
