"""Paints the liveries of a freight wagon: textures/paint.png for each of them, in every vehicle that wagon.py makes.

blender --background --factory-startup --python-exit-code 1 --python liveries.py -- <wagon> ../../vehicles [id]

wagon.py has LIVERIES: id -> function that gives back a finished Paint, and VEHICLES: the folders that get all of them, or id -> folders.
All companies are invented. The writing is in Inter, the font that comes with Blender (SIL Open Font License).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import sheet
from sheet import SCALE, View


def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


class Paint:
    """The whole texture. Colours are sRGB, as "#c4161c" or three numbers from 0 to 1."""

    def __init__(self, layout, colour):
        self.layout = layout
        self.image = np.ones((layout.size, layout.size, 3), np.float32) * (rgb(colour) if isinstance(colour, str) else np.array(colour))

    def fill(self, name, field, colour):
        """Colours a region where field(u, v) is above 0, with a smooth edge of one pixel. u and v are its metres to the right and upwards."""
        r = self.layout.regions[name]
        u, v = np.meshgrid(r.u0 + (np.arange(r.w) + 0.5) / r.scale, r.v1 - (np.arange(r.h) + 0.5) / r.scale)
        f = np.broadcast_to(field(u, v), u.shape).astype(np.float32)
        gy, gx = np.gradient(f)
        cover = np.where((gx == 0) & (gy == 0), f > 0, np.clip(f / np.maximum(np.hypot(gx, gy), 1e-9) + 0.5, 0, 1))
        part = self.image[r.y:r.y + r.h, r.x:r.x + r.w]
        part += ((rgb(colour) if isinstance(colour, str) else np.array(colour)) - part) * cover[..., None]

    def view(self, name):
        """To draw and write in the metres of a region, see View in sheet.py and writing.py."""
        r = self.layout.regions[name]
        s = r.scale / SCALE
        return View(self, r.x - r.u0 * r.scale, r.y + r.v1 * r.scale, ((s, 0), (0, s)))


def inside(u0, v0, u1, v1):
    """A rectangle for Paint.fill."""
    return lambda u, v: np.minimum(np.minimum(u - u0, u1 - u), np.minimum(v - v0, v1 - v))


def save(image, path):
    h, w = image.shape[:2]
    a = np.ones((h, w, 4), np.float32)
    a[..., :3] = np.clip(image[::-1], 0, 1)
    i = bpy.data.images.new("paint", w, h, alpha=False)
    i.pixels.foreach_set(a.ravel())
    os.makedirs(os.path.dirname(path), exist_ok=True)
    i.filepath_raw, i.file_format = path, "PNG"
    i.save()
    bpy.data.images.remove(i)
    print("SAVED", path, round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    name, folder, *wanted = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sheet.font["name"] = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource("DATAFILES"), "fonts", "Inter.woff2"))
    sys.modules["liveries"] = sys.modules["__main__"]
    import build
    wagon = build.load(name)
    for livery, make in wagon.LIVERIES.items():
        if not wanted or livery in wanted:
            image = make().image
            for vehicle in wagon.VEHICLES[livery] if isinstance(wagon.VEHICLES, dict) else wagon.VEHICLES:
                save(image, os.path.join(folder, vehicle, "liveries", livery, "textures", "paint.png"))
