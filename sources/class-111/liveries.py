"""Paints the liveries of the class 111: textures/paint.png for each of them, after the layout in textures.py.

blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles/class-111/liveries [id]

The railways are invented, and so are their names, signs and numbers. The colours remind of real ones, but no logo and no lettering is
copied. The writing is in Inter, the font that comes with Blender (SIL Open Font License).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from textures import s_of
from measures import *
import sheet
from sheet import SCALE, View
from textures import COLUMN_FRONT, COLUMN_REAR, FRONT_SCALE, HIGHEST, MIDDLE, ROW_FRONT, ROW_LEFT, ROW_RIGHT, ROW_ROOF, S_END, SIDE_SCALE, SIZE, grilles, _s, _z

ROWS = 677
HALF = 880  # pixels: half of the width of a front


def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


class Paint:
    """The whole texture, with the places on the locomotive for its pieces. Colours are sRGB."""

    def __init__(self, roof):
        self.image = np.ones((SIZE, SIZE, 3), np.float32) * rgb(roof)
        # Along the side, as it is seen from outside: u to the right, z above the rails. The two sides look the same.
        self.u = ((np.arange(SIZE) + 0.5 - MIDDLE) / SIDE_SCALE)[None].astype(np.float32)
        self.z = (HIGHEST - (np.arange(ROWS) + 0.5) / SIDE_SCALE)[:, None].astype(np.float32)
        self.wall = np.ones((ROWS, SIZE, 3), np.float32) * rgb(roof)
        # The front, seen from outside: x to the right, h is the height
        n = int(S_END * FRONT_SCALE) + 1
        self.x = ((np.arange(2 * HALF) + 0.5 - HALF) / FRONT_SCALE)[None].astype(np.float32)
        self.h = np.interp(S_END - (np.arange(n) + 0.5) / FRONT_SCALE, _s, _z)[:, None].astype(np.float32)
        self.nose = np.ones((n, 2 * HALF, 3), np.float32) * rgb(roof)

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
        """Writing is upright on both sides. `draw` gets a view with metres from the middle and above the rails, and 1 for the left side."""
        s = SIDE_SCALE / SCALE
        for row, k in ((ROW_LEFT, 1), (ROW_RIGHT, -1)):
            draw(View(self, MIDDLE, row + HIGHEST * SIDE_SCALE, ((s, 0), (0, s))), k)

    def both_ends(self, draw):
        """Metres from the middle, and the way up the front from its lower edge, see textures.s_of."""
        s = FRONT_SCALE / SCALE
        for column in (COLUMN_FRONT, COLUMN_REAR):
            draw(View(self, column, ROW_FRONT + S_END * FRONT_SCALE, ((s, 0), (0, s))))

    def put(self):
        """Brings the pieces to their places."""
        for row in (ROW_LEFT, ROW_RIGHT):
            self.image[row:row + ROWS] = self.wall
        for column in (COLUMN_FRONT, COLUMN_REAR):
            self.image[ROW_FRONT:ROW_FRONT + len(self.nose), column - HALF:column + HALF] = self.nose


# ---- Writing that all of them have

def check_digit(number):
    """The last figure of the number of a vehicle, by the rule of the UIC: every other figure counts twice."""
    s = 0
    for i, c in enumerate(reversed(number)):
        n = int(c) * (2 if i % 2 == 0 else 1)
        s += n // 10 + n % 10
    return str(-s % 10)


NUMBER = "111 481"  # invented: the real ones end at 227


def data(p, keeper):
    """Number, measures and weights on the frame, in the order of the real ones. Mass, length, pivots and brake weights are those in physics.json."""
    pale, red = tuple(rgb("#dcdedd")), tuple(rgb("#d8343a"))

    def draw(v, k):
        t = lambda s, u, z, size, align=0.5, c=pale: v.text(s, u, z, size * 1.2, c, align, bold=0.006)
        t(f"91 80 6{NUMBER}-{check_digit('91806' + NUMBER.replace(' ', ''))}  D-{keeper}", 0.45, 1.335, 0.075)
        t(f"{LENGTH:.2f} m".replace(".", ","), -3.95, 1.385, 0.042)
        t("7,90 m", -3.95, 1.325, 0.042)
        t("160 km/h", -3.30, 1.345, 0.048)
        t("KE-GPR-E-mZ   83 t", 3.10, 1.375, 0.042)
        for i, (kind, tons) in enumerate((("R", "120 t"), ("P", "83 t"), ("G", "56 t"))):
            t(kind, 4.06, 1.375 - 0.060 * i, 0.042)
            t(tons, 4.33, 1.375 - 0.060 * i, 0.042, 1)
        v.fill([(2.20, 1.335), (2.62, 1.335), (2.62, 1.341), (2.20, 1.341)], pale)
        v.fill([(2.20, 1.405), (2.62, 1.405), (2.62, 1.411), (2.20, 1.411)], pale)
        t("Unt   LM   11.06.24", 2.41, 1.355, 0.036)
        for end, name in ((-1, "1"), (1, "2")):
            v.text(name if k > 0 else {"1": "2", "2": "1"}[name], end * 6.30, 1.250, 0.170, tuple(rgb("#f0f1ef")), bold=0.010)
        # Marks where it may be lifted
        for u in (-3.95, 3.95, -6.75, 6.75):
            z = 1.135 if abs(u) < 5 else 0.90
            v.fill([(u - 0.045, z + 0.035), (u + 0.045, z + 0.035), (u, z)], pale)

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
    """Red with a grey band along the windows and a grey frame; two light fields at the front with the sign between them [3], [4]."""
    red, pale, grey, white = "#c4161c", "#dcdddd", "#4b5156", tuple(rgb("#f4f4f2"))
    p = Paint(red)
    p.side(np.ones(1), red)
    p.side(GREY_TOP - p.z, grey)
    p.side(np.minimum(5.030 - np.abs(p.u), np.minimum(p.z - 2.755, 3.570 - p.z)), grey)
    p.front(np.ones(1), red)
    p.front(GREY_TOP - p.h, grey)
    x = np.abs(p.x)
    p.front(np.minimum(np.minimum(x - 0.300, 1.130 - x), np.minimum(p.h - 1.870, 2.190 - p.h)), pale)
    p.put()
    p.both_sides(lambda v, k: wb(v, -2.02 if k > 0 else 2.02, 1.98, 0.42, white))

    def end(v):
        wb(v, 0.0, s_of(1.945), 0.228, white)
        v.text(f"{NUMBER}-{check_digit(NUMBER.replace(' ', ''))}", 0.0, s_of(1.585), 0.175, white, bold=0.012)

    p.both_ends(end)
    data(p, "WB")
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
    print("FONT", sheet.font["name"].name)
    for name, make in LIVERIES.items():
        if not wanted or name in wanted:
            save(grilles(make().image), os.path.join(folder, name, "textures", "paint.png"))
