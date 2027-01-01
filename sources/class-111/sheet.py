"""Draws the black panels of the cab with their signs into one picture: without any program besides Blender, whose font writes the texts.
Beside the colours there are pictures of how rough and how metallic everything is, and of its height for the normal map."""
import math
import bpy
import numpy as np

SIZE = 4096, 3072  # pixels
SCALE = 1650.0  # pixels for a metre
SWATCH = 32
PANEL, WHITE, DIM = (0.034, 0.034, 0.036), (0.80, 0.81, 0.82), (0.45, 0.46, 0.47)
# Plain colours for small parts, as they are in a picture (sRGB)
COLOURS = {
    "black": (0.085, 0.087, 0.090), "soft": (0.045, 0.045, 0.047), "grey": (0.27, 0.28, 0.29), "ring": (0.80, 0.80, 0.77), "white": (0.88, 0.88, 0.85),
    "red": (0.80, 0.06, 0.05), "green": (0.10, 0.62, 0.22), "yellow": (0.95, 0.72, 0.03), "orange": (0.95, 0.55, 0.05), "blue": (0.05, 0.30, 0.75), "steel": (0.62, 0.63, 0.64),
    "bezel": (0.19, 0.195, 0.20), "dark": (0.02, 0.02, 0.022), "silver": (0.70, 0.71, 0.72),
    "plate": (0.050, 0.049, 0.050), "drum": (0.27, 0.235, 0.20), "gloss": (0.03, 0.03, 0.033), "tube": (0.40, 0.47, 0.53), "navy": (0.07, 0.10, 0.42), "desk": (0.335, 0.435, 0.345), "pale": (0.70, 0.69, 0.63), "brass": (0.72, 0.56, 0.28), "wood": (0.66, 0.47, 0.20), "blind": (0.52, 0.51, 0.49),
}
# How rough and how metallic the plain colours are
FINISH = {"black": (0.42, 0), "soft": (0.72, 0), "grey": (0.5, 0), "ring": (0.38, 0), "white": (0.32, 0), "red": (0.28, 0), "green": (0.28, 0), "yellow": (0.35, 0), "orange": (0.25, 0), "blue": (0.3, 0),
          "steel": (0.30, 1), "bezel": (0.50, 0), "dark": (0.9, 0), "silver": (0.26, 1),
          "plate": (0.45, 0), "drum": (0.35, 0), "gloss": (0.12, 0), "tube": (0.38, 0), "navy": (0.25, 0), "desk": (0.5, 0), "pale": (0.5, 0), "brass": (0.28, 1), "wood": (0.4, 0), "blind": (0.92, 0)}
PLAIN = 0.60  # the black lacquer of the panels
_glyphs = {}
font = {}  # "name": another font for the writing than the one built into Blender


def _triangles(text, bold=0.0, lean=0.0):
    """The triangles of a text of size 1, and its width."""
    key = text, bold, lean, "name" in font
    if key not in _glyphs:
        c = bpy.data.curves.new("text", "FONT")
        if font:
            c.font = font["name"]
        c.body, c.offset, c.shear = text, bold, lean
        o = bpy.data.objects.new("text", c)
        bpy.context.collection.objects.link(o)
        bpy.context.view_layer.update()
        m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        m.calc_loop_triangles()
        p = np.array([v.co[:2] for v in m.vertices]).reshape(-1, 2)
        _glyphs[key] = [p[list(t.vertices)] for t in m.loop_triangles], (p[:, 0].max() if len(p) else 0.0)
        bpy.data.objects.remove(o)
        bpy.data.curves.remove(c)
    return _glyphs[key]


class Sheet:
    def __init__(self):
        self.image = np.ones((SIZE[1], SIZE[0], 3), np.float32) * np.array(PANEL, np.float32)
        self.rough, self.metal, self.height = (np.full(self.image.shape[:2], v, np.float32) for v in (PLAIN, 0.0, 0.0))
        self.names = list(COLOURS)
        self.bright = []  # places that get more light: x, y, width, height, factor
        for i, c in enumerate(COLOURS.values()):
            y = SIZE[1] - SWATCH
            here = slice(y, None), slice(i * SWATCH, (i + 1) * SWATCH)
            self.image[here] = c
            self.rough[here], self.metal[here] = FINISH[self.names[i]]

    def swatch(self, name):
        return (self.names.index(name) + 0.5) * SWATCH / SIZE[0], SWATCH / 2 / SIZE[1]

    def region(self, x, y, u, v, w, h, scale=1.0):
        """A piece of the picture with its upper left corner at pixel (x, y), for the metres from (u, v) to (u + w, v + h)."""
        s = SCALE * scale
        if x + w * s > SIZE[0] or y + h * s > SIZE[1] - SWATCH:
            raise ValueError(f"The region at {x}, {y} does not fit")
        return View(self, x - u * s, y + (v + h) * s, ((scale, 0.0), (0.0, scale)))

    def finish(self):
        """Fingers have wiped and scratched the panels, and their lacquer has a grain. Rough, metal and the normal map, rows from the top."""
        shape = self.rough.shape
        panel = np.ones(shape, np.float32)
        panel[-SWATCH:] = 0
        worn = np.clip(grain(shape, 130, 1) * 0.5 + grain(shape, 40, 2) * 0.35, -1, 1)
        rough = self.rough + panel * (0.014 * worn + 0.02 * grain(shape, 3, 3))
        gx, gy = [np.gradient(self.height, axis=a) * SCALE for a in (1, 0)]
        fine = grain(shape, 3.2, 5)
        gx += panel * np.gradient(fine, axis=1) * 0.055
        gy += panel * np.gradient(fine, axis=0) * 0.055
        # Rows from the top here; green points up in glTF.
        n = np.stack([-gx, gy, np.ones(shape, np.float32)], 2)
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        return np.clip(rough, 0, 1), self.metal, n * 0.5 + 0.5


def grain(shape, wave, seed, wide=0.5):
    """Noise that repeats without a seam, with bumps of about `wave` pixels, and with 1 for its usual strength."""
    f = np.hypot(np.fft.fftfreq(shape[0])[:, None], np.fft.rfftfreq(shape[1])[None])
    f[0, 0] = 1
    a = np.random.default_rng(seed).standard_normal(shape, np.float32)
    a = np.fft.irfft2(np.fft.rfft2(a) * np.exp(-(np.log(f * wave) / wide) ** 2 / 2), shape)
    return (a / a.std()).astype(np.float32)


class View:
    """Draws in metres, to the right and upwards."""

    def __init__(self, sheet, x, y, m=((1.0, 0.0), (0.0, 1.0)), o=(0.0, 0.0)):
        self.sheet, self.x, self.y, self.m, self.o = sheet, x, y, np.array(m), np.array(o, float)

    def at(self, u, v, angle=0.0, scale=1.0):
        """The same surface seen from another place, turned to the left by degrees."""
        c, s = math.cos(math.radians(angle)) * scale, math.sin(math.radians(angle)) * scale
        return View(self.sheet, self.x, self.y, self.m @ np.array([[c, -s], [s, c]]), self.o + self.m @ np.array([u, v]))

    def pixels(self, p):
        q = np.asarray(p, float) @ self.m.T + self.o
        return np.stack([self.x + q[..., 0] * SCALE, self.y - q[..., 1] * SCALE], -1)

    def uv(self, u, v):
        x, y = self.pixels((u, v)).tolist()
        return x / SIZE[0], 1 - y / SIZE[1]

    def _mix(self, x0, y0, cover, colour):
        h, w = cover.shape
        a = self.sheet.image[y0:y0 + h, x0:x0 + w]
        a += (np.array(colour, np.float32) - a) * cover[..., None].astype(np.float32)

    def _box(self, p, margin=2):
        lo, hi = np.floor(p.min(0) - margin).astype(int), np.ceil(p.max(0) + margin).astype(int)
        h, w = self.sheet.image.shape[:2]
        return max(lo[0], 0), max(lo[1], 0), min(hi[0], w), min(hi[1], h)

    def stroke(self, points, width=0.0009, colour=WHITE, closed=False):
        p = self.pixels(points)
        if closed:
            p = np.concatenate([p, p[:1]])
        r = width * SCALE * math.sqrt(abs(np.linalg.det(self.m))) / 2
        x0, y0, x1, y1 = self._box(p, r + 2)
        y, x = np.mgrid[y0:y1, x0:x1] + 0.5
        d = np.full(x.shape, 1e9)
        for a, b in zip(p, p[1:]):
            e = b - a
            t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / max(e @ e, 1e-9), 0, 1)
            d = np.minimum(d, np.hypot(x - a[0] - e[0] * t, y - a[1] - e[1] * t))
        self._mix(x0, y0, np.clip(r + 0.5 - d, 0, 1), colour)

    def _fill(self, triangles, colour):
        self._mix(*self._cover(triangles), colour)

    def _cover(self, triangles):
        """How much of each pixel is in one of the triangles, with 4 x 4 samples."""
        q = np.array(triangles)
        x0, y0, x1, y1 = self._box(q.reshape(-1, 2))
        n = 4
        hit = np.zeros(((y1 - y0) * n, (x1 - x0) * n), bool)
        for t in (q - (x0, y0)) * n:
            lo, hi = np.maximum(np.floor(t.min(0)).astype(int), 0), np.ceil(t.max(0)).astype(int) + 1
            y, x = np.mgrid[lo[1]:min(hi[1], hit.shape[0]), lo[0]:min(hi[0], hit.shape[1])] + 0.5
            s = [(b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]
            inside = np.logical_and.reduce([k >= -1e-9 for k in s]) | np.logical_and.reduce([k <= 1e-9 for k in s])
            hit[lo[1]:lo[1] + inside.shape[0], lo[0]:lo[0] + inside.shape[1]] |= inside
        return x0, y0, hit.reshape(y1 - y0, n, x1 - x0, n).mean((1, 3))

    def raise_disc(self, u, v, r, metres):
        """Changes the height for the normal map."""
        a = np.arange(24) * math.pi / 12
        p = self.pixels(np.stack([u + r * np.cos(a), v + r * np.sin(a)], 1))
        x0, y0, c = self._cover([(p[0], p[i], p[i + 1]) for i in range(1, 23)])
        self.sheet.height[y0:y0 + c.shape[0], x0:x0 + c.shape[1]] += c.astype(np.float32) * metres

    def raise_box(self, u, v, w, h, metres):
        p = self.pixels([(u - w / 2, v - h / 2), (u + w / 2, v - h / 2), (u + w / 2, v + h / 2), (u - w / 2, v + h / 2)])
        x0, y0, c = self._cover([(p[0], p[1], p[2]), (p[0], p[2], p[3])])
        self.sheet.height[y0:y0 + c.shape[0], x0:x0 + c.shape[1]] += c.astype(np.float32) * metres

    def fill(self, points, colour=WHITE):
        """A shape without dents."""
        p = self.pixels(points)
        self._fill([(p[0], p[i], p[i + 1]) for i in range(1, len(p) - 1)], colour)

    def box(self, u, v, w, h, colour=WHITE, line=0.0):
        """Around the middle (u, v)."""
        p = [(u - w / 2, v - h / 2), (u + w / 2, v - h / 2), (u + w / 2, v + h / 2), (u - w / 2, v + h / 2)]
        self.stroke(p, line, colour, closed=True) if line else self.fill(p, colour)

    def ring(self, u, v, r, width=0.0009, colour=WHITE, start=0, end=360):
        a = np.radians(np.linspace(start, end, 33))
        self.stroke(np.stack([u + r * np.cos(a), v + r * np.sin(a)], 1), width, colour)

    def disc(self, u, v, r, colour=WHITE):
        a = np.arange(32) * math.pi / 16
        self.fill(np.stack([u + r * np.cos(a), v + r * np.sin(a)], 1), colour)

    def text(self, text, u, v, size=0.006, colour=WHITE, align=0.5, bold=0.0, lean=0.0):
        """(u, v) is on the line that the letters stand on; align 0 begins there, 1 ends there."""
        tris, width = _triangles(text, bold, lean)
        if tris:
            self._fill([self.pixels(t * size + (u - width * size * align, v)) for t in tris], colour)

    def arrow(self, u, v, angle, length=0.012, width=0.0010, colour=WHITE, head=0.0035):
        a = self.at(u, v, angle)
        a.stroke([(-length / 2, 0), (length / 2 - head * 0.6, 0)], width, colour)
        a.fill([(length / 2, 0), (length / 2 - head, head * 0.55), (length / 2 - head, -head * 0.55)], colour)

    def screw(self, u, v):
        self.raise_disc(u, v, 0.0046, -0.0003)
        self.raise_disc(u, v, 0.0018, -0.0006)
        self.disc(u, v, 0.0042, (0.09, 0.09, 0.095))
        self.ring(u, v, 0.0040, 0.0006, (0.17, 0.17, 0.17))
        self.disc(u, v, 0.0016, (0.01, 0.01, 0.01))
