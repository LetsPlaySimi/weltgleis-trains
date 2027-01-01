"""Paints the liveries of the three cars of the class 620: textures/paint.png for each car, with the layout in textures.py.

blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles [id]

The railway WB is invented, and so are its sign and the numbers. Red with a white band and a gray skirt are usual colors of real regional trains.
No logo and no lettering is a copy. The text is in Inter, the font that comes with Blender (SIL Open Font License). The game adds the dirt:
see `wear` in livery.json.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import hood
import sheet
from measures import *
from section import EDGE
from sheet import SCALE, View
from textures import COLUMN, FRONT_HIGH, FRONT_ROW, FRONT_SCALE, LONG, OVER, PLAIN, ROW, SIZE, WALL_SCALE, WIDE_ROW, joints, regions

HALF = 13.6  # meters from the middle of a side to the end of its picture
# Where the columns of a half start in the picture of the whole side: left front and rear, right front and rear
STARTS = [round((HALF - q) * WALL_SCALE) - 6 for q in (LONG[0], OVER, OVER, LONG[1])]
NEAR, FAR = DOOR[0], DOOR[1]


def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


class Paint:
    """The whole texture, with the places on the vehicle for its pieces. Colors are sRGB."""

    def __init__(self, car, roof):
        self.car, self.image, self.pieces = car, np.ones((SIZE, SIZE, 3), np.float32) * rgb(roof), regions(car)

    def fill(self, field, colour, where=("left", "right", "front", "end")):
        """Colors the places where field(x, y, z) is above 0, with a smooth edge of one pixel."""
        for rows, columns, x, y, z, which in self.pieces:
            if which in where:
                f = np.broadcast_to(field(x, y, z), x.shape).astype(np.float32)
                gy, gx = np.gradient(f)
                cover = np.clip(f / np.maximum(np.hypot(gx, gy), 1e-9) + 0.5, 0, 1)[..., None]
                self.image[rows, columns] += (rgb(colour) - self.image[rows, columns]) * cover

    def sides(self, draw):
        """Text is upright on both sides and can go across the middle. `draw` gets a view of the whole side with meters from the middle and above
        the rails, and 1 for the left side, where the front is on the left, or -1 for the right side."""
        for right, k in ((0, 1), (1, -1)):
            whole = np.zeros((ROW, round(2 * HALF * WALL_SCALE), 3), np.float32)
            halves = [((2 * right + rear) * ROW, STARTS[2 * right + rear]) for rear in ((0, 1) if k > 0 else (1, 0))]
            middle = whole.shape[1] // 2
            for (row, start), (a, b) in zip(halves, ((0, middle), (middle, whole.shape[1]))):
                a, b = max(a, start), min(b, start + WIDE_ROW)
                whole[:, a:b] = self.image[row:row + ROW, a - start:b - start]
            picture = type("Side", (), {"image": whole})
            s = WALL_SCALE / SCALE
            draw(View(picture, HALF * WALL_SCALE, 6 + EDGE * WALL_SCALE, ((s, 0), (0, s))), k)
            for row, start in halves:
                n = min(WIDE_ROW, whole.shape[1] - start)
                self.image[row:row + ROW, :n] = whole[:, start:start + n]

    def front(self, draw):
        """The front of the hood: meters from the middle, and along the hood above the edge of the opening for the coupler."""
        if self.car != "c":
            s = FRONT_SCALE / SCALE
            draw(View(self, COLUMN, FRONT_ROW + (hood.up(FRONT_HIGH) - hood.up(hood.OPENING[1])) * FRONT_SCALE, ((s, 0), (0, s))))


# ---- What all of them have

def check_digit(number):
    """The last digit of a vehicle number, by the rule of the UIC: each second digit counts two times."""
    s = 0
    for i, c in enumerate(reversed(number)):
        n = int(c) * (2 if i % 2 == 0 else 1)
        s += n // 10 + n % 10
    return str(-s % 10)


assert check_digit("95800620502") == "4" and check_digit("95800620010") == "8"  # as on two real cars

# Number, mass, length
VEHICLES = {
    "a": ("class-620-a", "95 80 0620 174", "47 t", "27,14 m"),
    "b": ("class-620-b", "95 80 0620 674", "50 t", "27,14 m"),
    "c": ("class-621", "95 80 0621 174", "41 t", "26,65 m"),
}


def wb(v, u, z, s, colour):
    """The sign of the invented railway WB, as on its other vehicles: the letters between two slanting bars."""
    tris, _ = sheet._triangles("WB", 0.045)
    points = np.array(tris).reshape(-1, 2)
    low, h = points[:, 1].min() * s, np.ptp(points[:, 1]) * s
    v.text("WB", u, z - low, s, colour, bold=0.045)
    for a in (-1, 1):
        c = u + a * s * 0.98
        v.fill([(c - 0.20 * s, z), (c + 0.02 * s, z), (c + 0.20 * s, z + h), (c - 0.02 * s, z + h)], colour)


def pictogram(v, u, z, s, what, blue="#1c2a55"):
    """A blue square with a white picture: a pram, a wheelchair or a bicycle."""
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
    else:
        a = np.radians(np.linspace(180, 360, 13))
        q.fill([(0.02 + 0.27 * np.cos(t), 0.03 + 0.25 * np.sin(t)) for t in a], white)
        a = np.radians(np.linspace(90, 180, 9))
        q.fill([(-0.01, 0.06)] + [(-0.01 + 0.24 * np.cos(t), 0.06 + 0.26 * np.sin(t)) for t in a], white)
        q.stroke([(0.28, 0.03), (0.37, 0.20)], w, white)
        for a in (-0.14, 0.17):
            q.disc(a, -0.31, 0.075, white)


def data(v, car, k, ink, pale):
    """The number on the white band, and measures and jacking points near it. [3]"""
    _, number, mass, length = VEHICLES[car]
    z = 1.02
    digits = number.replace(" ", "")
    end = -1 if k > 0 else 1  # the front is on the left of the left side
    v.text(f"{number}-{check_digit(digits)}  D-WB", end * 9.62, z - 0.015, 0.155, ink, 0.0 if k > 0 else 1.0, bold=0.004)
    t = lambda s, u, q, size, align=0.5: v.text(s, u, q, size, pale, align, bold=0.004)
    t(mass, -end * 5.0, 0.745, 0.075)
    t(length, -end * 5.5, 0.745, 0.075)
    v.arrow(-end * 5.28, 0.772, 0, 0.14, 0.006, pale, 0.035)
    v.arrow(-end * 5.72, 0.772, 180, 0.14, 0.006, pale, 0.035)
    t("140 km/h", -end * 6.8, 0.745, 0.075)
    for u in (-7.95, 7.95) if car == "c" else (-7.95, 7.95, end * 11.85):
        # Here a jack can lift the car
        v.fill([(u - 0.045, 1.000), (u, 0.955), (u + 0.045, 1.000)], ink)
        v.box(u, 1.012, 0.09, 0.010, ink)


def traffic_red(car):
    """Red with a white band and a gray skirt, a white line above the windows and light doors. First class has a yellow line."""
    red, white, skirt, roof, door, ink = "#c4161c", "#dcdcd4", "#565c5d", "#7a8285", "#d5d6d0", "#3a3d3e"
    p = Paint(car, roof)
    p.fill(lambda x, y, z: z * 0 + 1, red)
    body = ("left", "right", "end", "front")
    p.fill(lambda x, y, z: BAND - z, white, body)
    p.fill(lambda x, y, z: SOLE - z, skirt, body)
    p.fill(lambda x, y, z: np.minimum(np.minimum(z - 3.125, 3.235 - z), y - (SEAM if car != "c" else -14)), white, ("left", "right"))
    if car == "a":
        p.fill(lambda x, y, z: np.minimum(np.minimum(z - 3.125, 3.235 - z), np.minimum(y - SEAM, -8.10 - y)), "#e0b81e", ("left", "right"))
    # Doors
    p.fill(lambda x, y, z: np.minimum(np.minimum(np.abs(y) - NEAR, FAR - np.abs(y)), np.minimum(z - DOOR[2], DOOR[3] - z)), door, ("left", "right"))
    # The gray dome around the windscreen
    p.fill(lambda x, y, z: np.minimum(z - 3.50, 1.036 + (z - 3.51) * 0.12 - np.abs(x)), roof, ("front",))
    p.fill(lambda x, y, z: z - 3.72, roof, ("end",))
    u0, v0, u1, v1 = PLAIN
    p.image[v0:v1, u0:u0 + 250] = rgb(roof)
    p.image[v0:v1, u0 + 250:u1] = rgb("#8d918c")
    pale, dark, light = tuple(rgb(white)), tuple(rgb(ink)), tuple(rgb("#e6e6e0"))

    def side(v, k):
        end = -1 if k > 0 else 1
        for s in (-1, 1):
            first = car == "a" and s == end
            # Beside each door: the class, and what there is space for
            u = s * 4.30
            v.text("1" if first else "2", u, 2.36, 0.42, light, bold=0.012)
            for i, what in enumerate(("bicycle", "wheelchair", "pram")):
                pictogram(v, s * 2.075, 2.90 - 0.165 * i, 0.135, what)
        if car != "c":
            wb(v, end * 8.95, 1.285, 0.26, light)
        data(v, car, k, dark, light)

    p.sides(side)

    def front(v):
        up = lambda z: hood.up(z) - hood.up(hood.OPENING[1])
        v.text("620 174" if car == "a" else "620 674", 0.0, up(1.750), 0.122, light, bold=0.006)
        wb(v, 0.0, up(1.535), 0.19, light)

    p.front(front)
    p.image *= 1 - 0.45 * joints(car)[..., None]
    if car != "c":
        # The joints of the hood are dark rubber
        j = np.clip(joints(car, True) * 1.6, 0, 1)[..., None]
        p.image = p.image * (1 - j) + rgb("#1c1e1f") * j
    return p


LIVERIES = {"wb-traffic-red": traffic_red}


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
    for car, (vehicle, *_) in VEHICLES.items():
        for name, make in LIVERIES.items():
            if not wanted or name in wanted or car in wanted:
                save(make(car).image, os.path.join(folder, vehicle, "liveries", name, "textures", "paint.png"))
