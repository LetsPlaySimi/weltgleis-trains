"""Paints the liveries of the class 245: textures/paint.png for each of them, after the layout in textures.py.

blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles/class-245/liveries [id]

The railways are invented, and so are their names, signs and numbers. The colours remind of real ones, but no logo and no lettering is
copied. The writing is in Inter, the font that comes with Blender (SIL Open Font License).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import body
from measures import *
import sheet
from sheet import SCALE, View
from textures import COLUMN_FRONT, COLUMN_REAR, FRONT_SCALE, HIGHEST, MIDDLE, ROW_FRONT, ROW_LEFT, ROW_RIGHT, ROW_ROOF, SIDE_SCALE, SIZE, grilles

ROWS = ROW_RIGHT - ROW_LEFT
ROOF_ROWS = 256  # half of the width of the roof
CAB = -CAB_END
BETWEEN = -0.33  # y of the smooth wall between the plates over the engines


def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


class Paint:
    """The whole texture, with the places on the locomotive for its pieces. Colours are sRGB."""

    def __init__(self, roof):
        self.image = np.ones((SIZE, SIZE, 3), np.float32) * rgb(roof)
        # Along the side: u to the right of the picture, d away from the middle of the locomotive, z above the rails
        self.u = ((np.arange(SIZE) + 0.5 - MIDDLE) / SIDE_SCALE)[None].astype(np.float32)
        self.d, self.z = np.abs(self.u), (HIGHEST - (np.arange(ROWS) + 0.5) / SIDE_SCALE)[:, None].astype(np.float32)
        self.wall = np.ones((ROWS, SIZE, 3), np.float32) * rgb(roof)
        # The front, seen from outside: x to the right, h is the height
        n = int(body.S_ROOF * FRONT_SCALE) + 12
        self.x = ((np.arange(1436) + 0.5 - 718) / FRONT_SCALE)[None].astype(np.float32)
        up = body.S_ROOF - (np.arange(n) + 0.5) / FRONT_SCALE
        self.h = np.interp(up, body._ml, body._mp[:, 1])[:, None].astype(np.float32)
        self.nose = np.ones((n, 1436, 3), np.float32) * rgb(roof)

    @staticmethod
    def fill(image, field, colour):
        """Colours where the field is above 0, with a smooth edge of one pixel. The field may be any smooth function of the place."""
        f = np.broadcast_to(field, image.shape[:2]).astype(np.float32)
        gy, gx = np.gradient(f)
        cover = np.clip(f / np.maximum(np.hypot(gx, gy), 1e-9) + 0.5, 0, 1)
        image += (rgb(colour) - image) * cover[..., None]

    def side(self, field, colour):
        self.fill(self.wall, field, colour)

    def front(self, field, colour):
        self.fill(self.nose, field, colour)

    def both_sides(self, draw):
        """Writing is upright on both sides, so it cannot be mirrored. `draw` gets a view with metres from the middle and above the rails,
        and 1 for the left side, where the front is on the left of the picture, or -1 for the right one."""
        s = SIDE_SCALE / SCALE
        for row, k in ((ROW_LEFT, 1), (ROW_RIGHT, -1)):
            draw(View(self, MIDDLE, row + HIGHEST * SIDE_SCALE, ((s, 0), (0, s))), k)

    def both_ends(self, draw):
        """Metres from the middle, and the height; above CREASE it runs along the sloping sheet."""
        s = FRONT_SCALE / SCALE
        for column in (COLUMN_FRONT, COLUMN_REAR):
            draw(View(self, column, ROW_FRONT + (body.S_ROOF + NOSE_BOTTOM) * FRONT_SCALE, ((s, 0), (0, s))))

    def put(self, cab_roof):
        """Brings the pieces to their places. The roof of the cabs has a colour of its own, the one between them stays as it is."""
        for row in (ROW_LEFT, ROW_RIGHT):
            self.image[row:row + ROWS] = self.wall
        u = np.abs(np.arange(SIZE) + 0.5 - MIDDLE) / SIDE_SCALE
        self.image[ROW_ROOF - ROOF_ROWS:ROW_ROOF + ROOF_ROWS][:, u > CAB] = rgb(cab_roof)
        for column in (COLUMN_FRONT, COLUMN_REAR):
            self.image[ROW_FRONT:ROW_FRONT + len(self.nose), column - 718:column + 718] = self.nose


# ---- Writing that all of them have

def check_digit(number):
    """The last figure of the number of a vehicle, by the rule of the UIC: every other figure counts twice."""
    s = 0
    for i, c in enumerate(reversed(number)):
        n = int(c) * (2 if i % 2 == 0 else 1)
        s += n // 10 + n % 10
    return str(-s % 10)


assert check_digit("92801245208") == "4"  # as on the real 245 208-4


def data(p, series, keeper):
    """Number, measures and weights on the frame. Mass, length, speed and brake weights are those in physics.json."""
    pale = tuple(rgb("#d3d5d4"))

    def draw(v, k):
        t = lambda s, u, z, size, align=0.5: v.text(s, u, z, size * 1.2, pale, align, bold=0.006)
        t(f"92 80 1245 {series}-{check_digit('92801245' + series)}  D-{keeper}", 1.35, 1.185, 0.095)
        t("83 t", -1.45, 1.265, 0.060)
        t("160 km/h", -1.45, 1.170, 0.060)
        for a, z in ((180, 1.110), (0, 1.110)):
            v.arrow(-0.62 if a else 0.62, z, a, 0.34, 0.008, pale, 0.045)
        t("18,90 m", 0.0, 1.087, 0.062)
        for i, (kind, tons) in enumerate((("G", "66 t"), ("P", "97 t"), ("R", "129 t"))):
            z = 1.340 - 0.075 * i
            v.box(3.40, z, 0.44, 0.068, pale, 0.006)
            v.stroke([(3.30, z - 0.034), (3.30, z + 0.034)], 0.006, pale)
            t(kind, 3.24, z - 0.020, 0.052)
            t(tons, 3.46, z - 0.020, 0.052)
        # Where it may be lifted, and which cab this is
        for u in (-2.541, 2.541):
            v.fill([(u - 0.05, 1.015), (u + 0.05, 1.015), (u, 1.095)], tuple(rgb("#d8b400")))
        for end, name in ((-1, "1"), (1, "2")):
            v.text(name, end * k * 7.335, 1.170, 0.150, tuple(rgb("#f0f1ef")), bold=0.010)

    p.both_sides(draw)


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

def traffic_red():
    """Red above a grey frame, with a silver roof and two light fields at the front."""
    red, pale, frame, white = "#c4161c", "#dcdddd", "#4b5156", tuple(rgb("#f4f4f2"))
    p = Paint("#7e868b")
    p.side(np.where(p.d > CAB, 1.0, CANT - p.z), red)
    p.side(np.where(p.d > CAB, SOLE, SOLE_MID) - p.z, frame)
    p.front(np.ones(1), red)
    x = np.abs(p.x)
    p.front(np.minimum(np.minimum(x - 0.36, 1.085 - x), np.minimum(p.h - 1.885, 2.140 - p.h)), pale)
    p.put(red)
    p.both_sides(lambda v, k: wb(v, k * BETWEEN, 2.02, 0.42, white))

    def end(v):
        wb(v, 0.0, 1.925, 0.200, white)
        v.text("245 061", 0.0, 1.575, 0.115, white, bold=0.012)

    p.both_ends(end)
    data(p, "061", "WB")
    return p


NAME = "Küstentakt"


def coast():
    """Turquoise heads cut at a slant, dark blue between them with a white line, and a white edge of the roof."""
    light, dark, pale, white = "#12a0b5", "#1a2857", "#e6e9ea", tuple(rgb("#f4f6f6"))
    p = Paint("#6f777d")
    p.side(np.where(p.d > CAB, 1.0, p.z - CANT), pale)
    p.side(np.where(p.d > CAB, 1.0, CANT - p.z), dark)
    p.side(np.minimum(p.z - (SOLE_MID - 0.110), SOLE_MID - 0.004 - p.z), pale)
    # The cut goes on upright over the edge of the roof.
    cut = p.d - 7.02 + (np.minimum(p.z, CANT) - 1.50) * 1.50
    p.side(cut, light)
    p.front(np.ones(1), light)
    p.front(p.h - 2.235, dark)
    p.front(1.748 - p.h, dark)
    p.put(light)

    def sign(v, u, z, r, colour, ground):
        """The sign: a clock whose lower half is the sea."""
        v.disc(u, z, r, colour)
        v.disc(u, z, r * 0.84, ground)
        v.stroke([(u, z + r * 0.62), (u, z + r * 0.05), (u + r * 0.42, z + r * 0.26)], r * 0.13, colour)
        t = np.linspace(-1, 1, 25)
        for i, w in enumerate((0.70, 0.52)):
            v.stroke([(u + r * w * a, z - r * (0.26 + 0.28 * i) + r * 0.075 * np.sin(a * w * 9.0)) for a in t], r * 0.13, colour)

    def side(v, k):
        u = k * BETWEEN
        v.text(NAME, u, 2.20, 0.62, white, bold=0.014)
        v.text("Immer der Küste nach", u, 1.88, 0.262, white, bold=0.0)
        for end in (-1, 1):
            # Below the side window, between the slope and the door
            c = end * 7.62
            sign(v, c, 2.300, 0.135, white, tuple(rgb(light)))
            v.text(NAME, c, 2.035, 0.140, white, bold=0.010)
            v.text("unterwegs mit WB", c, 1.925, 0.072, white)

    p.both_sides(side)
    p.both_ends(lambda v: v.text("245 261", 0.0, 1.935, 0.150, white, bold=0.008))
    data(p, "261", "WB")
    return p


LIVERIES = {"wb-traffic-red": traffic_red, "kuestentakt": coast}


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
            save(grilles(make().image), os.path.join(folder, name, "textures", "paint.png"))
