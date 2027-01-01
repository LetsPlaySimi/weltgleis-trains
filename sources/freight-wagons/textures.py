"""The pictures for the materials, all calculated: where painted faces lie in `paint`, joints and ribs as a normal map, shadows."""
import math
import numpy as np
import os
import bpy


class Region:
    """
    A rectangle of `paint` that shows a surface of the wagon as it is seen from outside. Its left edge is at u0 metres and its upper edge at
    v1 metres. `to` turns points in space (N x 3) into metres to the right and upwards (N x 2).
    """

    def __init__(self, x, y, width, height, scale, u0, v1, to):
        self.x, self.y, self.w, self.h, self.scale, self.u0, self.v1, self.to = x, y, round(width * scale), round(height * scale), scale, u0, v1, to

    def pixels(self, uv):
        uv = np.asarray(uv, float)
        return np.stack([self.x + (uv[..., 0] - self.u0) * self.scale, self.y + (self.v1 - uv[..., 1]) * self.scale], -1)


# The usual ways to look at a wagon. +X is its left side, the front is at -Y; writing is upright on both sides.
LEFT, RIGHT = (lambda p: np.stack([p[:, 1], p[:, 2]], 1)), (lambda p: np.stack([-p[:, 1], p[:, 2]], 1))
FRONT, REAR = (lambda p: np.stack([p[:, 0], p[:, 2]], 1)), (lambda p: np.stack([-p[:, 0], p[:, 2]], 1))
TOP = lambda p: np.stack([p[:, 1], -p[:, 0]], 1)  # from above with the front on the left and the left side below


class Layout:
    """The regions of `paint` by name. A face belongs to the region that its island is called after."""

    def __init__(self, size=4096):
        self.size, self.regions = size, {}

    def add(self, name, *args):
        r = self.regions[name] = Region(*args)
        if r.x < 0 or r.y < 0 or r.x + r.w > self.size or r.y + r.h > self.size:
            raise ValueError(f"{name} ends at {r.x + r.w}, {r.y + r.h}, outside of the texture")
        for other, o in self.regions.items():
            if other != name and r.x < o.x + o.w and o.x < r.x + r.w and r.y < o.y + o.h and o.y < r.y + r.h:
                raise ValueError(f"{name} overlaps {other}")
        return r

    def place(self, island, pts, normals):
        """
        The corners of a painted face in the texture. An island "left" is laid out as it is; "left*" gets one colour, that of its middle:
        for bars, edges and other small parts that stand out of the surface.
        """
        pts = np.asarray(pts, float)
        r = self.regions[island.rstrip("*")]
        q = r.pixels(r.to(pts.mean(0)[None] if island.endswith("*") else pts))
        if island.endswith("*"):
            q = np.repeat(q, len(pts), 0)
        lo, hi = (r.x, r.y), (r.x + r.w, r.y + r.h)
        if (q < np.array(lo) - 2).any() or (q > np.array(hi) + 2).any():
            raise ValueError(f"A face of {island} lies outside of its region: {pts.round(2).tolist()}")
        return [(u / self.size, 1 - v / self.size) for u, v in np.clip(q, lo, hi)]


class Relief:
    """Heights in metres on `paint`, for what is too fine to be modelled: joints, welds, ribs, dents in the normal map."""

    def __init__(self, layout):
        self.layout, self.h = layout, np.zeros((layout.size, layout.size), np.float32)

    def field(self, name, f):
        """Adds f(u, v), calculated for all pixels of a region, in metres."""
        r = self.layout.regions[name]
        u = r.u0 + (np.arange(r.w) + 0.5) / r.scale
        v = r.v1 - (np.arange(r.h) + 0.5) / r.scale
        self.h[r.y:r.y + r.h, r.x:r.x + r.w] += np.broadcast_to(f(u[None], v[:, None]), (r.h, r.w)).astype(np.float32)

    def line(self, name, a, b, width=0.008, height=-0.003):
        """A joint (height below 0) or weld from a to b in metres, upright or level."""
        (u0, v0), (u1, v1) = np.minimum(a, b), np.maximum(a, b)
        self.field(name, lambda u, v: height * np.clip(1 - np.hypot(np.maximum(np.maximum(u0 - u, u - u1), 0), np.maximum(np.maximum(v0 - v, v - v1), 0)) / width, 0, 1))

    def picture(self):
        """The normal map, rows from the bottom, green upwards."""
        scale = np.zeros_like(self.h)
        for r in self.layout.regions.values():
            scale[r.y:r.y + r.h, r.x:r.x + r.w] = r.scale
        gx, gy = (np.roll(self.h, -1, 1) - np.roll(self.h, 1, 1)) * scale / 2, (np.roll(self.h, -1, 0) - np.roll(self.h, 1, 0)) * scale / 2
        for r in self.layout.regions.values():  # the edges would see the neighbour
            for g in (gx, gy):
                g[[r.y, r.y + r.h - 1], r.x:r.x + r.w] = 0
                g[r.y:r.y + r.h, [r.x, r.x + r.w - 1]] = 0
        n = np.stack([-gx, gy, np.ones_like(gx)], 2)
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        return (n * 0.5 + 0.5)[::-1]


# ---- Pictures

def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def picture(name, rgb, folder, colour=False, kind="PNG"):
    """Saves a picture (rows from the bottom) and gives it back for Blender."""
    h, w = rgb.shape[:2]
    a = np.ones((h, w, 4), np.float32)
    a[..., :3] = rgb if rgb.ndim == 3 else rgb[..., None]
    i = bpy.data.images.new(name, w, h, alpha=False, float_buffer=False)
    i.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    i.pixels.foreach_set(np.clip(a, 0, 1).ravel())
    path = os.path.join(folder, f"{name}.{'jpg' if kind == 'JPEG' else 'png'}")
    i.filepath_raw, i.file_format = path, kind
    i.save(quality=93) if kind == "JPEG" else i.save()
    bpy.data.images.remove(i)
    i = bpy.data.images.load(path)
    i.name = name
    i.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    return i


def noise(p, scale, seed=0):
    """Smooth noise from 0 to 1 at points in space, so that it goes on across the seams of a texture."""
    q = p * scale + seed * 17.3
    i = np.floor(q).astype(np.int64)
    f = (q - i).astype(np.float32)
    f = f * f * (3 - 2 * f)
    out = np.zeros(p.shape[:-1], np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = (i[..., 0] + dx) * 374761393 + (i[..., 1] + dy) * 668265263 + (i[..., 2] + dz) * 2147483647 + seed * 1274126177
                h = (h ^ (h >> 13)) * 1274126177
                r = ((h ^ (h >> 16)) & 0xFFFF).astype(np.float32) / 65535
                out += r * (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
    return out


def clouds(p, scale, seed=0):
    return noise(p, scale, seed) * 0.55 + noise(p, scale * 2.3, seed + 1) * 0.28 + noise(p, scale * 5.1, seed + 2) * 0.17


def bake(objects, image, what, samples, others_visible=True):
    """Bakes shadows ("AO") or what the material glows with into a picture, and gives it back as numbers."""
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = samples
    s.cycles.use_denoising = False
    s.render.bake.margin = 6
    s.render.bake.use_clear = False
    hidden = []
    if not others_visible:
        hidden = [o for o in s.objects if o not in objects and not o.hide_render]
        for o in hidden:
            o.hide_render = True
    for o in objects:
        for x in s.objects:
            x.select_set(x == o)
        bpy.context.view_layer.objects.active = o
        for m in o.data.materials:
            t = m.node_tree.nodes.get("bake") or m.node_tree.nodes.new("ShaderNodeTexImage")
            t.name, t.image = "bake", image
            m.node_tree.nodes.active = t
        bpy.ops.object.bake(type=what)
    for o in hidden:
        o.hide_render = False


def numbers(image):
    a = np.empty(image.size[0] * image.size[1] * 4, np.float32)
    image.pixels.foreach_get(a)
    return a.reshape(image.size[1], image.size[0], 4)


def blank(name, size):
    i = bpy.data.images.new(name, size, size, alpha=True, float_buffer=True, is_data=True)
    i.generated_color = (0, 0, 0, 0)
    return i


def glow(material, what):
    """Lets a material shine with one of its own properties, so that it can be baked."""
    t = material.node_tree
    n = t.nodes
    out = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    e = n.get("glow") or n.new("ShaderNodeEmission")
    e.name = "glow"
    if what in ("tint", "metal"):
        a = n.new("ShaderNodeAttribute")
        a.attribute_name = "tint"
        t.links.new(a.outputs["Color" if what == "tint" else "Alpha"], e.inputs["Color"])
    else:
        g = n.new("ShaderNodeNewGeometry")
        if what == "place":
            # Colours cannot be negative
            m = n.new("ShaderNodeVectorMath")
            m.operation, m.inputs[1].default_value = "ADD", (20, 20, 20)
            t.links.new(g.outputs["Position"], m.inputs[0])
            t.links.new(m.outputs[0], e.inputs["Color"])
        else:
            m = n.new("ShaderNodeVectorMath")
            m.operation, m.inputs[1].default_value = "ADD", (1, 1, 1)
            t.links.new(g.outputs["Normal"], m.inputs[0])
            t.links.new(m.outputs[0], e.inputs["Color"])
    t.links.new(e.outputs[0], out.inputs["Surface"])


def connect(material, colour=None, orm=None, normal=None, factor=None, shade=None):
    """
    The pictures of a material, in the way that the glTF exporter understands. `factor` is a colour that the picture is multiplied with,
    `shade` a picture of the shadows for the second UV map.
    """
    t = material.node_tree
    n, l = t.nodes, t.links
    for x in list(n):
        if x.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"):
            n.remove(x)
    b = n["Principled BSDF"]
    l.new(b.outputs[0], next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs["Surface"])
    if colour:
        i = n.new("ShaderNodeTexImage")
        i.image, i.location = colour, (-700, 300)
        if factor:
            f = n.new("ShaderNodeMix")
            f.data_type, f.blend_type, f.location = "RGBA", "MULTIPLY", (-300, 300)
            f.inputs[0].default_value = 1
            f.inputs[7].default_value = (*factor, 1)
            l.new(i.outputs["Color"], f.inputs[6])
            l.new(f.outputs[2], b.inputs["Base Color"])
        else:
            l.new(i.outputs["Color"], b.inputs["Base Color"])
    if orm:
        i, s = n.new("ShaderNodeTexImage"), n.new("ShaderNodeSeparateColor")
        i.image, i.location, s.location = orm, (-900, 0), (-500, 0)
        l.new(i.outputs["Color"], s.inputs[0])
        l.new(s.outputs[1], b.inputs["Roughness"])
        l.new(s.outputs[2], b.inputs["Metallic"])
        g = bpy.data.node_groups.get("glTF Material Output")
        if not g:
            g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
            g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        o = n.new("ShaderNodeGroup")
        o.node_tree, o.location = g, (0, -400)
        if shade:
            i, u = n.new("ShaderNodeTexImage"), n.new("ShaderNodeUVMap")
            i.image, i.location, u.uv_map, u.location = shade, (-300, -700), "shade", (-600, -700)
            l.new(u.outputs[0], i.inputs[0])
            l.new(i.outputs["Color"], o.inputs["Occlusion"])
        else:
            l.new(s.outputs[0], o.inputs["Occlusion"])
    if normal:
        i, m = n.new("ShaderNodeTexImage"), n.new("ShaderNodeNormalMap")
        i.image, i.location, m.location = normal, (-700, -400), (-300, -400)
        l.new(i.outputs["Color"], m.inputs["Color"])
        l.new(m.outputs[0], b.inputs["Normal"])
