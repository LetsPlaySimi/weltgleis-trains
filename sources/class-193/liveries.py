"""Paints the liveries of the class 193: textures/paint.png for each of them, after the layout in textures.py.

blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles/class-193/liveries [id]

The railways are invented, and so are their names, signs and numbers. The colours remind of real ones, but no logo and no lettering is
copied. The writing is in Inter, the font that comes with Blender (SIL Open Font License).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import body
from body import SLOTS, panel_edge, vee
from measures import *
import sheet
from sheet import SCALE, View, grain
from textures import COLUMN_FRONT, COLUMN_REAR, FRONT_SCALE, HIGHEST, MIDDLE, ROW_FRONT, ROW_LEFT, ROW_RIGHT, ROW_ROOF, SIDE_SCALE, SIZE

WALL = 3.24  # upper edge of the smooth wall beside the machine room
FRAME = "#26282b"


def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


class Paint:
    """The whole texture, with the places on the locomotive for its pieces. Colours are sRGB."""

    def __init__(self, roof, frame=FRAME):
        self.image = np.ones((SIZE, SIZE, 3), np.float32) * rgb(roof)
        rows = np.arange(700) + 0.5
        # Along the side: u to the right of the picture, d away from the middle of the locomotive, z above the rails
        self.u = ((np.arange(SIZE) + 0.5 - MIDDLE) / SIDE_SCALE)[None].astype(np.float32)
        self.d, self.z = np.abs(self.u), (HIGHEST - rows / SIDE_SCALE)[:, None].astype(np.float32)
        self.wall = np.ones((700, SIZE, 3), np.float32) * rgb(roof)
        # The front, seen from outside: x to the right, and as z the height, which goes on evenly up the windscreen
        n = int((body.S_END + (CREASE - NOSE_BOTTOM) * 1.02) * FRONT_SCALE) + 12
        self.x = ((np.arange(1424) + 0.5 - COLUMN_FRONT) / FRONT_SCALE)[None].astype(np.float32)
        up = body.S_END - (np.arange(n) + 0.5) / FRONT_SCALE
        self.h = np.where(up > 0, CREASE + up, CREASE + up / 1.02)[:, None].astype(np.float32)
        self.nose = np.ones((n, 1424, 3), np.float32) * rgb(roof)
        self.frame = frame

    @staticmethod
    def fill(image, field, colour, strength=1.0):
        """Colours where the field is above 0, with a smooth edge of one pixel. The field may be any smooth function of the place."""
        f = np.broadcast_to(field, image.shape[:2]).astype(np.float32)
        gy, gx = np.gradient(f)
        cover = np.clip(f / np.maximum(np.hypot(gx, gy), 1e-9) + 0.5, 0, 1) * strength
        image += (rgb(colour) - image) * cover[..., None]

    def side(self, field, colour, strength=1.0):
        self.fill(self.wall, field, colour, strength)

    def front(self, field, colour, strength=1.0):
        self.fill(self.nose, field, colour, strength)

    def blades(self, colour):
        """The bars between the slots of the front."""
        x, z = np.abs(self.x), self.h
        for i in range(4):
            t = lambda pair: pair[1] + (pair[0] - pair[1]) * np.clip((x - 0.27) / 0.71, 0, 1)
            top, low = t(SLOTS[i][1]) + 0.012, (t(SLOTS[i + 1][0]) if i < 3 else 1.36) - 0.012
            self.front(np.minimum(np.minimum(top - z, z - low), x - vee(z) - 0.0015), colour)

    def both_sides(self, draw):
        """Writing is upright on both sides, so it cannot be mirrored. `draw` gets a view with metres from the middle and above the rails."""
        s = SIDE_SCALE / SCALE
        for row in (ROW_LEFT, ROW_RIGHT):
            draw(View(self, MIDDLE, row + HIGHEST * SIDE_SCALE, ((s, 0), (0, s))))

    def both_ends(self, draw):
        s = FRONT_SCALE / SCALE
        for column in (COLUMN_FRONT, COLUMN_REAR):
            draw(View(self, column, ROW_FRONT + (body.S_END + CREASE * 1.02) * FRONT_SCALE, ((s, 0), (0, s * 1.02))))

    def put(self, cab_roof, turned=False):
        """Brings the pieces to their places, with dirt on them. `turned`: what is painted at one end of the side is at the same end of
        the locomotive on the other side too, so there it is mirrored."""
        self.side(np.minimum(SOLE - self.z, 1.0), self.frame)
        self._dirt()
        for row in (ROW_LEFT, ROW_RIGHT):
            self.image[row:row + 700] = self.wall[:, ::-1] if turned and row == ROW_RIGHT else self.wall
        # The roof of the cabs has the colour of its edges, the one between them stays as it is.
        y, x = np.arange(ROW_ROOF - 276, ROW_ROOF + 276), np.arange(SIZE)
        u = np.abs(x + 0.5 - MIDDLE) / SIDE_SCALE
        roof = self.image[y]
        soot = np.clip(0.5 + 0.16 * grain(roof.shape[:2], 260, 11, 0.9) + 0.05 * grain(roof.shape[:2], 24, 12, 0.9), 0, 1)
        roof[:, u > -CAB_END] = rgb(cab_roof)
        roof += (rgb("#3a332c") - roof) * (soot * np.where(u > -CAB_END, 0.07, 0.30))[..., None]
        self.image[y] = roof
        for column in (COLUMN_FRONT, COLUMN_REAR):
            a = column - COLUMN_FRONT
            self.image[ROW_FRONT:ROW_FRONT + len(self.nose), a:a + 1424] = self.nose

    def _dirt(self):
        shape = self.wall.shape[:2]
        dust, brown = rgb("#7a6a58"), rgb("#4a3b2e")
        big, mid = grain(shape, 260, 1, 0.9), grain(shape, 38, 2, 0.9)
        uneven = np.clip(0.6 + 0.17 * big + 0.07 * mid, 0, 1.3)
        # Dust from the wheels, thick on the frame and thinner up to the height of the door handles
        low = np.where(self.z > SOLE, 0.20 * np.exp(-(self.z - SOLE) / 0.30), 0.26) * uneven
        self.wall += (dust - self.wall) * low[..., None]
        # What the rain washes down from the roof
        lines = np.clip(grain((8, SIZE), 9, 3)[4] * 0.5 + grain((8, SIZE), 34, 4)[4] * 0.6 - 0.2, 0, 1.5)[None]
        fall = np.clip((self.z - 2.0) / 1.25, 0, 1) * (self.z < WALL)
        self.wall += (brown - self.wall) * (0.09 * lines * fall * uneven)[..., None]
        shape = self.nose.shape[:2]
        # Insects and dust on the ends
        specks = np.clip((grain(shape, 7, 5) - 3.0) / 0.5, 0, 1) * 0.45
        film = 0.05 * np.clip(0.6 + 0.4 * grain(shape, 200, 6), 0, 1.4) + 0.10 * np.clip((1.75 - self.h) / 0.4, 0, 1)
        self.nose += (brown - self.nose) * np.clip(specks + film, 0, 1)[..., None]


# ---- Writing that all of them have

def check_digit(number):
    """The last figure of the number of a vehicle, by the rule of the UIC: every other figure counts twice."""
    s = 0
    for i, c in enumerate(reversed(number)):
        n = int(c) * (2 if i % 2 == 0 else 1)
        s += n // 10 + n % 10
    return str(-s % 10)


def data(p, country, series, keeper):
    """Number, measures and weights on the frame. Mass, length, speed and brake weights are those in physics.json."""
    pale = tuple(rgb("#c9cbc9"))
    digit = check_digit(f"91{country[0]}6193{series}")

    def draw(v):
        t = lambda s, u, z, size, align=0.5: v.text(s, u, z, size * 1.2, pale, align, bold=0.006)
        t(f"91 {country[0]} 6193 {series}-{digit}  {country[1]}-{keeper}", -4.72, 1.275, 0.095)
        t("87 t", -1.45, 1.325, 0.060)
        t("200 km/h", -1.45, 1.235, 0.060)
        v.arrow(-0.62, 1.300, 180, 0.34, 0.008, pale, 0.045)
        v.arrow(0.62, 1.300, 0, 0.34, 0.008, pale, 0.045)
        t("18,98 m", 0.0, 1.277, 0.065)
        for i, (kind, tons) in enumerate((("G", "70 t"), ("P", "101 t"), ("R", "135 t"))):
            z = 1.375 - 0.075 * i
            v.box(3.10, z, 0.44, 0.068, pale, 0.006)
            v.stroke([(3.00, z - 0.034), (3.00, z + 0.034)], 0.006, pale)
            t(kind, 2.94, z - 0.020, 0.052)
            t(tons, 3.16, z - 0.020, 0.052)
        t("15 kV 16,7 Hz   25 kV 50 Hz", 4.70, 1.325, 0.052)
        t("1,5 kV =   3 kV =", 4.70, 1.235, 0.052)
        # Where it may be lifted
        for u in (-5.62, 5.62):
            v.fill([(u - 0.05, 1.05), (u + 0.05, 1.05), (u, 1.13)], tuple(rgb("#d8b400")))
        # High voltage, on the edge of the roof
        for u in (-6.12, 6.12):
            tri = lambda r: [(u + r * np.cos(a), 3.52 + r * np.sin(a)) for a in np.radians((90, 210, 330))]
            v.fill(tri(0.085), (0.05, 0.05, 0.05))
            v.fill(tri(0.068), tuple(rgb("#f2bd12")))
            v.stroke([(u + 0.008, 3.555), (u - 0.012, 3.520), (u + 0.010, 3.520), (u - 0.006, 3.488)], 0.008, (0.05, 0.05, 0.05))

    p.both_sides(draw)


def number(p, series, colour):
    p.both_ends(lambda v: v.text(f"193 {series}", 0.86, 2.125, 0.085, colour, 1, bold=0.008))


def broad(v, s, u, z, size, colour, align=0.5, lean=0.0):
    """Bold writing in the font built into Blender: letters of Inter get holes when they are made this bold."""
    inter = sheet.font.pop("name")
    v.text(s, u, z, size, colour, align, bold=0.030, lean=lean)
    sheet.font["name"] = inter


# ---- The liveries

def flexi_train():
    """All green, with large writing and two slanting stripes behind each door."""
    green, deep, white = "#6fce08", "#4fa300", tuple(rgb("#f6f8f2"))
    p = Paint("#4d5256")
    cab = p.d > 5.9
    p.side(np.where(cab, 1.0, WALL + 0.02 - p.z), green)
    for a in (0.0, 0.30):
        s = p.d - 4.95 - a + (p.z - SOLE) * 0.32
        p.side(np.minimum(np.minimum(s, 0.17 - s), WALL - p.z), deep)
    p.front(np.ones(1), green)
    p.front(p.h - CREASE - 0.02, "#3d4246")
    p.put(green)
    p.both_sides(lambda v: broad(v, "FLEXI-TRAIN", 0.0, 1.90, 1.22, white, lean=0.18))
    p.both_ends(lambda v: broad(v, "FLEXI-TRAIN", -0.10, 2.095, 0.140, white, lean=0.18))
    data(p, ("80", "D"), "705", "FLEXI")
    number(p, "705", white)
    return p


def traffic_red():
    """Red with a light grey foot and light bars at the front."""
    red, pale, white = "#c4161c", "#d9dadb", tuple(rgb("#f4f4f2"))
    p = Paint("#8d9296")
    p.side(np.where(p.d > 5.9, 1.0, WALL + 0.02 - p.z), red)
    p.side(np.minimum(1.60 - p.z, p.z - 1.3), pale)
    p.front(np.ones(1), red)
    p.blades(pale)
    p.put(red)

    def sign(v, u, z, s):
        """The letters between two slanting bars."""
        tris, _ = sheet._triangles("WB", 0.045)
        points = np.array(tris).reshape(-1, 2)
        low, h = points[:, 1].min() * s, np.ptp(points[:, 1]) * s
        v.text("WB", u, z - low, s, white, bold=0.045)
        for a in (-1, 1):
            c = u + a * s * 0.98
            v.fill([(c - 0.20 * s, z), (c + 0.02 * s, z), (c + 0.20 * s, z + h), (c - 0.02 * s, z + h)], white)

    p.both_sides(lambda v: sign(v, 0.0, 1.98, 1.15))
    p.both_ends(lambda v: sign(v, 0.0, 2.080, 0.190))
    data(p, ("80", "D"), "812", "WB")
    number(p, "812", white)
    return p


def vltavske_drahy():
    """White above a river in two blues, the heads dark blue."""
    white, dark, light, ink = "#eceff0", "#17356f", "#2c8fd0", tuple(rgb("#17356f"))
    p = Paint("#555c63")
    p.side(np.where(p.d > 5.9, 1.0, WALL + 0.02 - p.z), white)
    # The river: two waves, the nearer one darker
    waves = lambda a, b, c, k: a + b * np.sin(p.u * k + c) + 0.35 * b * np.sin(p.u * k * 2.3 + c * 1.7)
    p.side(waves(2.03, 0.12, 0.6, 0.95) - p.z, light)
    p.side(waves(1.75, 0.09, 2.2, 1.25) - p.z, "#1f66ae")
    # A blue edge under the roof, which widens over the cab and comes down to the lamps
    s = np.clip((p.d - 5.4) / 3.2, 0, 1)
    edge = 3.10 - 0.16 * s - 1.05 * s ** 3.2
    p.side(np.minimum(p.z - edge, np.where(p.d > 5.9, 1.0, WALL + 0.02 - p.z)), light)
    p.side(p.z - edge - 0.20 - 0.33 * s ** 3.2, dark)  # meets the edge under the windscreen
    p.side(np.where(p.d < 5.9, p.z - WALL - 0.02, -1.0), "#555c63")
    # Around the corner everything below the windscreen is light blue as at the front.
    p.front(np.ones(1), light)
    p.front(p.h - CREASE - 0.09, dark)
    p.blades(white)
    p.put(dark)

    def river(v, u, z, r, colour, ground):
        """The sign: a ring with a river that winds through it."""
        v.disc(u, z, r, colour)
        v.disc(u, z, r * 0.84, ground)
        for k in (-1, 0, 1):
            a = np.linspace(-1, 1, 25)
            line = [(u + r * 0.62 * t * (1 - 0.18 * abs(k)), z + r * (0.30 * k + 0.11 * np.sin(t * 4.4))) for t in a]
            v.stroke(line, r * 0.15, colour)

    def side(v):
        river(v, -3.55, 2.60, 0.27, ink, tuple(rgb(white)))
        v.text("Vltavské dráhy", -3.12, 2.475, 0.40, ink, 0, bold=0.012)

    def end(v):
        river(v, 0.0, 2.150, 0.088, tuple(rgb(white)), tuple(rgb(light)))
        v.text("VD", -0.86, 2.112, 0.115, tuple(rgb(white)), 0, bold=0.022)

    p.both_sides(side)
    p.both_ends(end)
    data(p, ("54", "CZ"), "731", "VD")
    number(p, "731", tuple(rgb(white)))
    return p


def mountains(p, seed, base, high, count, lit, shaded, snow=None, snow_shaded=None):
    """A range of peaks. The light comes from the left, so their right sides are darker, with a jagged edge between the two."""
    r = np.random.default_rng(seed)
    step = 13.4 / count
    tops = -6.7 + step * (np.arange(count) + 0.5 + r.uniform(-0.28, 0.28, count))
    heights = r.uniform(0.62, 1.0, count)
    valleys = np.concatenate([[-7.4], (tops[1:] + tops[:-1]) / 2 + r.uniform(-0.12, 0.12, count - 1) * step, [7.4]])
    deep = r.uniform(0.05, 0.32, count + 1)
    u, h = np.zeros(2 * count + 1), np.zeros(2 * count + 1)
    u[0::2], u[1::2], h[0::2], h[1::2] = valleys, tops, deep, heights
    # Small steps on the way up and down
    fine = np.linspace(-7.4, 7.4, 420)
    line = np.interp(fine, u, h) + r.normal(size=420) * 0.016 + np.interp(fine, np.linspace(-7.4, 7.4, 70), r.normal(size=70)) * 0.030
    top = base + high * np.interp(p.u, fine, line)
    jag = lambda t, k: np.abs((t * k) % 2 - 1) - 0.5
    down = np.maximum(top - p.z, 0)
    # The foot of a mountain lies in front of the next one, so the valleys do not run straight down.
    foot = p.u - 0.38 * down - 0.10 * jag(p.z, 5.1) * np.minimum(down * 5, 1)
    which = np.searchsorted(valleys, foot).clip(1, count) - 1
    edge = p.u - tops[which] - 0.16 * down - 0.10 * jag(p.z, 7.3) * np.minimum(down * 5, 1) - 0.06 * jag(p.z, 17.0) * np.minimum(down * 5, 1)
    area = np.minimum(top - p.z, WALL - p.z)
    p.side(area, lit)
    p.side(np.minimum(area, edge), shaded)
    if snow:
        limit = base + high * 0.60 + 0.085 * jag(p.u, 3.1) + 0.055 * jag(p.u + 0.2, 7.7) + 0.06 * np.sin(p.u * 1.7 + seed)
        p.side(np.minimum(area, p.z - limit), snow)
        p.side(np.minimum(np.minimum(area, p.z - limit), edge), snow_shaded)


def alpine():
    """Red heads cut at a slant, and between them mountains under a pale sky."""
    red, white = "#cf1220", tuple(rgb("#f7f7f5"))
    p = Paint("#4b5056")
    # The sky gets lighter towards the mountains.
    t = np.clip((p.z - 1.9) / 1.4, 0, 1)[..., None]
    sky = rgb("#e9eef1") * (1 - t) + rgb("#a9c1d3") * t
    p.wall[:] = np.where((p.z < WALL + 0.02)[..., None], sky, p.wall)
    mountains(p, 5, 1.80, 0.86, 7, "#93a9b9", "#7d95a8", "#f7f9fa", "#cfdce5")
    mountains(p, 12, 1.52, 0.72, 9, "#607a8e", "#4c6579", "#e6edf1", "#b4c5d1")
    mountains(p, 31, 1.34, 0.44, 12, "#3b5264", "#2e4252")
    cut = p.d - 5.55 - (p.z - SOLE) * 0.38
    p.side(np.minimum(cut + 0.16, np.where(p.d > 5.9, 1.0, WALL + 0.02 - p.z)), "#f7f7f5")
    p.side(np.minimum(cut, np.where(p.d > 5.9, 1.0, WALL + 0.02 - p.z)), red)
    p.side(np.where(p.d > 5.96, p.z - 3.30, -1.0), red)
    p.front(np.ones(1), red)
    p.front(p.h - CREASE - 0.02, "#2f3338")
    p.put(red)

    def peaks(v, u, z, s, colour):
        """The sign: two peaks in one line."""
        v.stroke([(u - 0.62 * s, z), (u - 0.20 * s, z + 0.62 * s), (u + 0.03 * s, z + 0.28 * s), (u + 0.20 * s, z + 0.50 * s), (u + 0.58 * s, z)], 0.105 * s, colour)

    ink = tuple(rgb("#22303c"))

    def side(v):
        peaks(v, -3.55, 2.72, 0.46, tuple(rgb(red)))
        v.text("HBB", -3.15, 2.72, 0.42, ink, 0, bold=0.030)
        v.text("Helvetische Bundesbahnen", -2.36, 2.72, 0.27, ink, 0, bold=0.008)

    def end(v):
        peaks(v, -0.155, 2.105, 0.150, white)
        v.text("HBB", -0.035, 2.105, 0.130, white, 0, bold=0.030)

    p.both_sides(side)
    p.both_ends(end)
    data(p, ("85", "CH"), "764", "HBB")
    number(p, "764", white)
    return p


def gleispool():
    """Silver with dark ends, and a blue field at the rear only."""
    silver, dark, blue, white = "#8d9499", "#2b2f34", "#1c74c4", tuple(rgb("#f4f6f7"))
    p = Paint("#686f75")
    p.side(np.where(p.d > 5.9, 1.0, WALL + 0.02 - p.z), silver)
    # u is the way to the rear on the left side; put() mirrors it for the right one.
    field = lambda a, b: np.minimum(np.minimum(p.u - a, b - p.u), np.minimum(WALL + 0.02 - p.z, 1.0))
    p.side(field(4.02, 5.78), blue)
    p.side(field(3.80, 3.92), blue)
    p.side(field(3.64, 3.70), blue)
    p.front(np.ones(1), silver)
    p.front(p.h - CREASE - 0.02, dark)
    # A dark band over the flap, down to the first slot
    p.front(np.minimum(p.h - 1.965 + 0.05 * np.clip((0.98 - np.abs(p.x)) / 0.71, 0, 1), panel_edge(p.h) - np.abs(p.x)), dark)
    p.put(silver, turned=True)

    def rails(v, u, z, s, colour):
        """The sign: a track that runs into the distance."""
        for a in (-1, 1):
            v.fill([(u + a * 0.50 * s, z), (u + a * 0.33 * s, z), (u + a * 0.075 * s, z + s), (u + a * 0.125 * s, z + s)][::a], colour)
        for t, w in ((0.10, 0.085), (0.36, 0.062), (0.57, 0.045), (0.74, 0.032), (0.875, 0.022)):
            h = 0.62 - 0.47 * t
            v.box(u, z + (t + w / 2) * s, 2 * h * s, w * s, colour)

    def side(v, end):
        rails(v, end * 4.90, 1.90, 0.98, white)
        broad(v, "GLEISPOOL", end * 3.44, 2.36, 0.72, tuple(rgb("#14283f")), 1 if end > 0 else 0)
        v.text("Lokomotiven auf Zeit", end * 3.44, 2.06, 0.25, tuple(rgb("#14283f")), 1 if end > 0 else 0, bold=0.004)

    for end, row in ((1, ROW_LEFT), (-1, ROW_RIGHT)):
        s = SIDE_SCALE / SCALE
        side(View(p, MIDDLE, row + HIGHEST * SIDE_SCALE, ((s, 0), (0, s))), end)
    p.both_ends(lambda v: broad(v, "GLEISPOOL", -0.86, 2.115, 0.115, white, 0))
    data(p, ("80", "D"), "620", "GPOOL")
    number(p, "620", white)
    return p


LIVERIES = {"flexi-train": flexi_train, "wb-traffic-red": traffic_red, "vd-river": vltavske_drahy, "hbb-alpine": alpine, "gleispool": gleispool}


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
