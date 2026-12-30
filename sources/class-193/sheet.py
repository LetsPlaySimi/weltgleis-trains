"""Draws the black panels of the cab with their signs into one picture: without any program besides Blender, whose font writes the texts."""
import math
import bpy
import numpy as np

SIZE = 4096, 2048  # pixels
SCALE = 1650.0  # pixels for a metre
SWATCH = 32
PANEL, WHITE, DIM = (0.045, 0.047, 0.050), (0.80, 0.81, 0.82), (0.45, 0.46, 0.47)
# Plain colours for small parts, as they are in a picture (sRGB)
COLOURS = {
    "black": (0.085, 0.087, 0.090), "soft": (0.045, 0.045, 0.047), "grey": (0.27, 0.28, 0.29), "ring": (0.80, 0.80, 0.77), "white": (0.88, 0.88, 0.85),
    "red": (0.80, 0.06, 0.05), "yellow": (0.95, 0.72, 0.03), "orange": (0.95, 0.55, 0.05), "blue": (0.05, 0.30, 0.75), "steel": (0.62, 0.63, 0.64),
    "cloth": (0.105, 0.115, 0.185), "cloth2": (0.075, 0.080, 0.130), "bezel": (0.19, 0.195, 0.20), "dark": (0.02, 0.02, 0.022), "silver": (0.70, 0.71, 0.72),
}
_glyphs = {}


def _triangles(text):
    """The triangles of a text of size 1, and its width."""
    if text not in _glyphs:
        c = bpy.data.curves.new("text", "FONT")
        c.body = text
        o = bpy.data.objects.new("text", c)
        bpy.context.collection.objects.link(o)
        bpy.context.view_layer.update()
        m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        m.calc_loop_triangles()
        p = np.array([v.co[:2] for v in m.vertices]).reshape(-1, 2)
        _glyphs[text] = [p[list(t.vertices)] for t in m.loop_triangles], (p[:, 0].max() if len(p) else 0.0)
        bpy.data.objects.remove(o)
        bpy.data.curves.remove(c)
    return _glyphs[text]


class Sheet:
    def __init__(self):
        self.image = np.ones((SIZE[1], SIZE[0], 3), np.float32) * np.array(PANEL, np.float32)
        self.next = 0
        self.names = list(COLOURS)
        for i, c in enumerate(COLOURS.values()):
            y = SIZE[1] - SWATCH
            self.image[y:, i * SWATCH:(i + 1) * SWATCH] = c

    def swatch(self, name):
        return (self.names.index(name) + 0.5) * SWATCH / SIZE[0], SWATCH / 2 / SIZE[1]

    def region(self, x, y, u, v, w, h):
        """A piece of the picture with its upper left corner at pixel (x, y), for the metres from (u, v) to (u + w, v + h)."""
        if x + w * SCALE > SIZE[0] or y + h * SCALE > SIZE[1] - SWATCH:
            raise ValueError(f"The region at {x}, {y} does not fit")
        return View(self, x - u * SCALE, y + (v + h) * SCALE)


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
        x, y = self.pixels((u, v))
        return x / SIZE[0], 1 - y / SIZE[1]

    def _mix(self, x0, y0, cover, colour):
        h, w = cover.shape
        a = self.sheet.image[y0:y0 + h, x0:x0 + w]
        a += (np.array(colour, np.float32) - a) * cover[..., None].astype(np.float32)

    def _box(self, p, margin=2):
        lo, hi = np.floor(p.min(0) - margin).astype(int), np.ceil(p.max(0) + margin).astype(int)
        return max(lo[0], 0), max(lo[1], 0), min(hi[0], SIZE[0]), min(hi[1], SIZE[1])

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
        """Triangles in pixels, with 4 x 4 samples for each pixel."""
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
        self._mix(x0, y0, hit.reshape(y1 - y0, n, x1 - x0, n).mean((1, 3)), colour)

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

    def text(self, text, u, v, size=0.006, colour=WHITE, align=0.5):
        """(u, v) is on the line that the letters stand on; align 0 begins there, 1 ends there."""
        tris, width = _triangles(text)
        if tris:
            self._fill([self.pixels(t * size + (u - width * size * align, v)) for t in tris], colour)

    def arrow(self, u, v, angle, length=0.012, width=0.0010, colour=WHITE, head=0.0035):
        a = self.at(u, v, angle)
        a.stroke([(-length / 2, 0), (length / 2 - head * 0.6, 0)], width, colour)
        a.fill([(length / 2, 0), (length / 2 - head, head * 0.55), (length / 2 - head, -head * 0.55)], colour)

    def screw(self, u, v):
        self.disc(u, v, 0.0042, (0.09, 0.09, 0.095))
        self.ring(u, v, 0.0040, 0.0006, (0.17, 0.17, 0.17))
        self.disc(u, v, 0.0016, (0.01, 0.01, 0.01))
