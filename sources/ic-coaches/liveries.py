"""Paints the liveries of both coaches: textures/paint.png for each of them, after the layout in textures.py.

blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles [id]

The railways are invented, and so are their names, signs and numbers. The colours remind of real ones, but no logo and no lettering is
copied. The writing is in Inter, the font that comes with Blender (SIL Open Font License).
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
from textures import CLOTH, COLUMN_FRONT, COLUMN_REAR, END_TOP, FRONT_SCALE, HIGHEST, LONG, MARGIN, ROOF, ROOF_SCALE, ROW, ROWS, ROW_FRONT, SIDE_SCALE, SIZE, spread

WIDE = 460  # pixels of the ends to each side of the middle


def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def fill(image, field, colour):
    """Colours where the field is above 0, with a smooth edge of one pixel. The field may be any smooth function of the place."""
    f = np.broadcast_to(field, image.shape[:2]).astype(np.float32)
    gy, gx = np.gradient(f)
    cover = np.clip(f / np.maximum(np.hypot(gx, gy), 1e-9) + 0.5, 0, 1)
    image += (rgb(colour) - image) * cover[..., None]


class Picture:
    def __init__(self, h, w, colour):
        self.image = np.ones((h, w, 3), np.float32) * rgb(colour)


class Paint:
    """The whole texture, with the places on the coach for its pieces. `y` is the way along the coach with the front at the lower values,
    `z` the height above the rails. Colours are sRGB."""

    def __init__(self, trailer, body, roof, end):
        self.trailer, self.body, self.roof, self.end = trailer, body, roof, end
        w = round(2 * LONG * SIDE_SCALE) + 2 * MARGIN
        self.middle = MARGIN + LONG * SIDE_SCALE
        u = ((np.arange(w) + 0.5 - self.middle) / SIDE_SCALE)[None].astype(np.float32)
        self.z = (HIGHEST - (np.arange(ROW) + 0.5) / SIDE_SCALE)[:, None].astype(np.float32)
        # Both sides as they are seen from outside: on the left one the front is at the left
        self.walls = {s: (Picture(ROW, w, body), s * u) for s in (1, -1)}
        # The front of the driving trailer. Its picture follows the surface, so the places are calculated from the shape.
        n = int(nose.S_TOP * FRONT_SCALE) + 12
        xs = np.linspace(-1.3, 1.3, 53)
        across = np.array([spread(x) * FRONT_SCALE for x in xs])
        x = np.interp(np.arange(2 * WIDE) + 0.5 - WIDE, across, xs)
        rows = np.linspace(0, nose.S_TOP, 60)
        grid = np.array([[nose.front(q, s)[2] for q in np.linspace(-1.3, 1.3, 27)] for s in rows])
        s = np.clip(nose.S_TOP - (np.arange(n) + 0.5) / FRONT_SCALE, 0, nose.S_TOP)
        by_x = np.array([np.interp(x, np.linspace(-1.3, 1.3, 27), g) for g in grid])
        self.x = x[None].astype(np.float32)
        self.h = np.stack([np.interp(s, rows, by_x[:, c]) for c in range(2 * WIDE)], 1).astype(np.float32)
        self.nose = Picture(n, 2 * WIDE, body)

    def side(self, field, colour):
        """`field` gets y and z."""
        for picture, y in self.walls.values():
            fill(picture.image, field(y, self.z), colour)

    def front(self, field, colour):
        """`field` gets x and z."""
        if self.trailer:
            fill(self.nose.image, field(self.x, self.h), colour)

    def write(self, draw):
        """`draw` gets a view with metres to the right of the middle and above the rails, and 1 for the left side or -1 for the right one."""
        k = SIDE_SCALE / SCALE
        for s, (picture, _) in self.walls.items():
            draw(View(picture, self.middle, HIGHEST * SIDE_SCALE, ((k, 0), (0, k))), s)

    def write_front(self, z, draw):
        """`draw` gets a view with its middle at the height z."""
        if self.trailer:
            k = FRONT_SCALE / SCALE
            draw(View(self.nose, WIDE, (nose.S_TOP - nose.s_of(z)) * FRONT_SCALE, ((k, 0), (0, k))))

    def finish(self, cloth, skirt):
        """Roof and skirt, then every piece at its place."""
        nose_too = lambda y: np.where(y < SEAM, -1.0, 1.0) if self.trailer else 1.0
        self.side(lambda y, z: np.minimum(z - GUTTER, nose_too(y)), self.roof)
        self.side(lambda y, z: np.minimum(SOLE - z, nose_too(y)), skirt)
        image = np.ones((SIZE, SIZE, 3), np.float32) * rgb(self.body)
        half = MARGIN + round(LONG * SIDE_SCALE)
        for s, (picture, _) in self.walls.items():
            for end, start in ((-1, 0), (1, half - MARGIN)):
                row = ROWS[s, s * end]
                piece = picture.image[:, start:start + half + MARGIN]
                image[row:row + ROW, :piece.shape[1]] = piece
        for e, column in ROOF.items():
            image[:ROW_FRONT - 20, column - 175:column + 175] = rgb(self.roof)
        if self.trailer:
            image[:MARGIN + round((SEAM + LONG) * ROOF_SCALE), ROOF[-1] - 175:ROOF[-1] + 175] = rgb(self.body)
        for column in (COLUMN_FRONT, COLUMN_REAR):
            image[ROW_FRONT - 6:, column - WIDE:column + WIDE] = rgb(self.end)
        if self.trailer:
            image[ROW_FRONT:ROW_FRONT + len(self.nose.image), COLUMN_FRONT - WIDE:COLUMN_FRONT + WIDE] = self.nose.image
        x, y, n = CLOTH
        image[y:y + n, x:x + n] = rgb(cloth)
        return image


# ---- Writing that all of them have

def check_digit(number):
    """The last figure of the number of a vehicle, by the rule of the UIC: every other figure counts twice."""
    s = 0
    for i, c in enumerate(reversed(number)):
        n = int(c) * (2 if i % 2 == 0 else 1)
        s += n // 10 + n % 10
    return str(-s % 10)


def data(p, series, keeper, ink):
    """Number, measures and weights. Mass, length, speed and brake weights are those in physics.json."""
    ink = tuple(rgb(ink))
    first, kind = ("61 80 80-91", "Bpmbdzf") if p.trailer else ("61 80 20-94", "Bpmz")
    digit = check_digit((first + series).replace(" ", "").replace("-", ""))
    mass, weights = ("48 t", (("G", "43 t"), ("P", "53 t"), ("R", "72 t"))) if p.trailer else ("45 t", (("G", "43 t"), ("P", "54 t"), ("R", "71 t")))

    def draw(v, s):
        if p.trailer and s < 0:
            v = v.at(-3.30, 0.0)  # there the front door is in the way
        t = lambda q, u, z, size, align=0.0: v.text(q, u, z, size, ink, align, bold=0.006)
        t(f"{first} {series}-{digit}  D-{keeper}   {kind}", 1.75, 0.965, 0.100)
        v.stroke([(5.42, 0.945), (6.62, 0.945), (6.62, 1.055), (5.42, 1.055)], 0.007, ink, closed=True)
        v.stroke([(5.86, 0.945), (5.86, 1.055)], 0.007, ink)
        t("200", 5.50, 0.966, 0.095)
        t("26,4 m", 5.93, 0.968, 0.085)
        for i, (a, b) in enumerate(weights):
            u = 7.00 + 0.42 * i
            v.stroke([(u, 0.945), (u + 0.38, 0.945), (u + 0.38, 1.055), (u, 1.055)], 0.006, ink, closed=True)
            t(f"{a} {b}", u + 0.19, 0.973, 0.075, 0.5)
        t(mass, 8.35, 0.968, 0.085)

    p.write(draw)


def class_signs(p, ink):
    """The large 2 for the second class beside the doors, with the number of seats."""
    ink = tuple(rgb(ink))

    def draw(v, s):
        for y in ((-5.735, 9.35) if p.trailer else (-10.17, 10.17)):
            v.text("2", s * y, 2.50, 0.45, ink, 0.5, bold=0.004)

    p.write(draw)


def broad(v, s, u, z, size, colour, align=0.5, lean=0.0):
    """Bold writing in the font built into Blender: letters of Inter get holes when they are made this bold."""
    inter = sheet.font.pop("name")
    v.text(s, u, z, size, colour, align, bold=0.030, lean=lean)
    sheet.font["name"] = inter


def wb(v, u, z, s, colour):
    """The sign of WB: the letters between two slanting bars, as on its locomotives. z is the lower edge."""
    points = np.array(sheet._triangles("WB", 0.045)[0]).reshape(-1, 2)
    low, h = points[:, 1].min() * s, np.ptp(points[:, 1]) * s
    v.text("WB", u, z - low, s, colour, bold=0.045)
    for a in (-1, 1):
        c = u + a * s * 0.98
        v.fill([(c - 0.20 * s, z), (c + 0.02 * s, z), (c + 0.20 * s, z + h), (c - 0.02 * s, z + h)], colour)


# ---- The liveries

STRIPE = 1.31, 1.61  # measured in the photo named [3] in measures.py
FIELD = 1.865  # lower edge of the dark field around the windscreen


def face(p, colour):
    """The dark field around the windscreen."""
    top = sorted((x, z + 0.050) for x, z in nose.SCREEN if z > 3)
    edge = lambda x: np.interp(x, [q[0] for q in top], [q[1] for q in top])
    p.front(lambda x, z: np.minimum(np.minimum(z - FIELD, edge(x) - z), 1.085 + 0.085 * (z - FIELD) / 1.4 - np.abs(x)), colour)


def striped(trailer, stripe, cloth):
    """Light grey with one stripe below the windows. On the driving trailer it begins behind the front with a slanting edge."""
    p = Paint(trailer, "#dfe0dd", "#666b70", "#4a4f53")
    start = lambda y, z: y + 11.42 - 0.62 * (z - STRIPE[0]) if trailer else np.ones(1)
    p.side(lambda y, z: np.minimum(np.minimum(z - STRIPE[0], STRIPE[1] - z), start(y, z)), stripe)
    face(p, "#43484d")
    class_signs(p, "#5b6064")
    return p


def wb_intercity(trailer):
    """The stripe is red, with the sign of the railway in a gap of it."""
    red = "#d5141b"
    p = striped(trailer, red, None)
    ink = tuple(rgb(red))
    where = 9.28 if trailer else 10.17

    def draw(v, s):
        for u in ((s * where,) if trailer else (-where,)):
            # On the driving trailer the gap reaches to the board with the destination.
            v.box(u + (0.16 * s if trailer else 0), sum(STRIPE) / 2, 1.34 if trailer else 1.02, STRIPE[1] - STRIPE[0] + 0.03, tuple(rgb(p.body)))
            wb(v, u, STRIPE[0] + 0.03, 0.36, ink)

    p.write(draw)
    p.write_front(1.47, lambda v: wb(v, 0.0, -0.10, 0.27, ink))
    data(p, "118" if trailer else "812", "WB", "#4c5155")
    return p.finish("#c3c6c8", "#4d5257")


def flexi_stripe(trailer):
    """The same with a green stripe and the name of the other railway."""
    green, white = "#62c106", tuple(rgb("#ffffff"))
    p = striped(trailer, green, None)
    where = (-3.4, 7.2) if trailer else (-8.2, 8.2)

    def draw(v, s):
        for y in where:
            broad(v, "FLEXI-TRAIN", s * y, STRIPE[0] + 0.070, 0.265, white, lean=0.18)

    p.write(draw)
    p.write_front(1.47, lambda v: broad(v, "FLEXI-TRAIN", 0.0, -0.045, 0.150, tuple(rgb("#4fa300")), lean=0.18))
    data(p, "131" if trailer else "847", "FLEXI", "#4c5155")
    return p.finish("#8fce45", "#4d5257")


def flexi_train(trailer):
    """All green, with large writing below the windows and two slanting stripes beside the doors, like its locomotives."""
    green, deep, white = "#6fce08", "#4fa300", tuple(rgb("#f6f8f2"))
    p = Paint(trailer, green, "#b4b9ba", "#34383c")
    for middle, way in (((-8.55, -1), (10.55, 1)) if trailer else ((-10.55, -1), (10.55, 1))):
        for a in (0.0, 0.30):
            def bar(y, z, middle=middle, way=way, a=a):
                d = way * (y - middle) + a + (z - SOLE) * 0.32 - 0.6
                return np.minimum(d, 0.17 - d)
            p.side(bar, deep)
    face(p, "#3d4246")
    where = (-3.0, 5.6) if trailer else (-5.3, 5.3)
    p.write(lambda v, s: [broad(v, "FLEXI-TRAIN", s * y, 1.23, 0.70, white, lean=0.18) for y in where])
    p.write_front(1.47, lambda v: broad(v, "FLEXI-TRAIN", 0.0, -0.045, 0.150, white, lean=0.18))
    class_signs(p, "#f6f8f2")
    data(p, "126" if trailer else "835", "FLEXI", "#1f3a08")
    return p.finish("#8fce45", "#34383c")


LIVERIES = {"wb-intercity": wb_intercity, "flexi-train": flexi_train, "flexi-train-stripe": flexi_stripe}


def save(image, path):
    a = np.ones((SIZE, SIZE, 4), np.float32)
    a[..., :3] = np.clip(image[::-1], 0, 1)
    i = bpy.data.images.new("paint", SIZE, SIZE, alpha=False)
    i.pixels.foreach_set(a.ravel())
    os.makedirs(os.path.dirname(path), exist_ok=True)
    i.filepath_raw, i.file_format = path, "PNG"
    i.save()
    bpy.data.images.remove(i)
    print("SAVED", path, round(os.path.getsize(path) / 1e6, 2), "MB")


if __name__ == "__main__":
    folder, *wanted = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sheet.font["name"] = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource("DATAFILES"), "fonts", "Inter.woff2"))
    for name, make in LIVERIES.items():
        if not wanted or name in wanted:
            for vehicle in ("ic-coach", "ic-driving-trailer"):
                save(make(vehicle == "ic-driving-trailer"), os.path.join(folder, vehicle, "liveries", name, "textures", "paint.png"))
