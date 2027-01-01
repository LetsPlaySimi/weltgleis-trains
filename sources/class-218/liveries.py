"""Paints the liveries of the class 218: textures/paint.png for each of them, after the layout in textures.py.

blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles/class-218/liveries [id]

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

ROWS = ROW_RIGHT - ROW_LEFT
HALF = 850  # pixels: half of the width of a front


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


NUMBER = "218 481"  # invented


def data(p, keeper):
    """Number, measures and weights on the frame. Mass, length, speed and brake weights are those in physics.json."""
    pale = tuple(rgb("#d3d5d4"))

    def draw(v, k):
        t = lambda s, u, z, size, align=0.5: v.text(s, u, z, size * 1.2, pale, align, bold=0.006)
        t(f"92 80 1{NUMBER}-{check_digit('92801' + NUMBER.replace(' ', ''))}  D-{keeper}", 3.05, 1.260, 0.090)
        t("79 t", -4.95, 1.440, 0.055)
        for i, (kind, tons) in enumerate((("G", "53 t"), ("P", "70 t"), ("R", "95 t"))):
            t(kind, -5.07, 1.365 - 0.070 * i, 0.050)
            t(tons, -4.88, 1.365 - 0.070 * i, 0.050)
        t("16,40 m", -2.95, 1.340, 0.055)
        t("8,60 m", -2.95, 1.255, 0.055)
        t("140 km/h", -3.70, 1.290, 0.060)
        for end, name in ((-1, "1"), (1, "2")):
            v.text(name if k > 0 else {"1": "2", "2": "1"}[name], end * (6.42 if end < 0 else 5.60), 1.300, 0.150, tuple(rgb("#f0f1ef")), bold=0.010)
        # Warnings of the wire above
        for u in (-6.215, 5.330):
            v.fill([(u + 0.005, 3.40), (u + 0.035, 3.40), (u + 0.012, 3.315), (u + 0.035, 3.32), (u - 0.008, 3.215), (u + 0.003, 3.29), (u - 0.022, 3.285)], tuple(rgb("#e0b400")))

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
    """Red above a grey frame, a grey roof, the field of the windows in the colour of metal, and a light stripe at the front."""
    red, pale, frame, white = "#c4161c", "#dcdddd", "#4b5156", tuple(rgb("#f4f4f2"))
    p = Paint("#6b7176")
    p.side(np.ones(1), red)
    p.side(SOLE - p.z, frame)
    y0, y1, z0, z1 = BAND
    p.side(np.minimum(np.minimum(p.u - y0 - 0.01, y1 - 0.01 - p.u), np.minimum(p.z - z0 - 0.01, z1 - 0.01 - p.z)), "#8d9194")
    p.front(np.ones(1), red)
    p.front(SOLE - p.h, frame)
    x = np.abs(p.x)
    p.front(np.minimum(np.minimum(x - 0.400, 1.285 - x), np.minimum(p.h - 2.150, 2.480 - p.h)), pale)
    p.put()
    p.both_sides(lambda v, k: wb(v, -1.52 if k > 0 else -0.28, 2.02, 0.40, white))

    def end(v):
        wb(v, 0.0, s_of(2.195), 0.290, white)
        v.text(f"{NUMBER}-{check_digit(NUMBER.replace(' ', ''))}", -0.62, s_of(2.680), 0.150, white, bold=0.012)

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
