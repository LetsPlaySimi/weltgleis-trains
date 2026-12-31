"""What the six small trains on the anniversary livery have in common: their places on the wall, the camera, the light, the outlines, the picture.

Each train has a script of its own with `build()`, which makes the model in the empty scene, and `POINTS`, places on it with where they are to
appear on the wall (one coordinate may be None: it is then found on the model). The camera is calculated from these. Models are in metres as the vehicles are: front towards -Y, x = 0 in the middle, z = 0 on the
rails, the side of +X is the left one.

blender --background --factory-startup --python-exit-code 1 --python <train>.py -- <folder for the pictures> [quick]

makes <train>-left.png and <train>-right.png, for the two sides of the locomotive. They are mirror images, except for the writing.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

SCALE = 442  # pixels for a metre of the wall in the pictures, twice the texture of the locomotive
# The part of the wall each picture covers, on the right side of the locomotive, where cab 1 is on the right: metres from its middle to the right and
# above the rails. The trains of then look to cab 2 and show their left side (+X), those of today look to cab 1 and show their right side.
WINDOWS = {
    "class_103": (-5.10, 1.96, -3.70, 3.20),
    "class_120": (-4.12, 1.96, -2.62, 3.20),
    "class_101": (-3.00, 1.96, -1.55, 3.20),
    "ic_trailer": (1.50, 1.96, 2.95, 3.20),
    "ic2_trailer": (2.45, 1.96, 3.85, 3.20),
    "ic2_kiss": (3.25, 1.96, 4.95, 3.20),
}
SHADOW = {"class_103", "class_120", "class_101"}  # these stand on the ground, those of today are cut out


def linear(c):
    c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] if isinstance(c, str) else c
    return tuple(k / 12.92 if k <= 0.04045 else ((k + 0.055) / 1.055) ** 2.4 for k in c)


def material(name, colour, rough=0.35, metal=0.0, glow=0.0):
    """`colour` as "#rrggbb" (sRGB), as in liveries.py."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value = (*linear(colour), 1)
    b["Roughness"].default_value, b["Metallic"].default_value = rough, metal
    if glow:
        b["Emission Color"].default_value, b["Emission Strength"].default_value = (*linear(colour), 1), glow
    return m


def glass(name, low, high, z0, z1, rough=0.12):
    """Panes as on the pictures: nothing to be seen behind them, and the sky in them, from one colour at the height z0 to another one at z1."""
    m = material(name, low, rough)
    t = m.node_tree
    g, x, k, c = (t.nodes.new(i) for i in ("ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeMix"))
    c.data_type = "RGBA"
    k.inputs["From Min"].default_value, k.inputs["From Max"].default_value = z0, z1
    c.inputs[6].default_value = (*linear(low), 1)
    c.inputs[7].default_value = (*linear(high), 1)
    t.links.new(g.outputs["Position"], x.inputs[0])
    t.links.new(x.outputs[2], k.inputs["Value"])
    t.links.new(k.outputs[0], c.inputs[0])
    t.links.new(c.outputs[2], t.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def writing(text, size, mat, at, right, up, bold=0.0, lean=0.0, inter=True, lift=0.004):
    """Letters around the middle `at` on a surface with the directions `right` and `up`; `size` is about the height of a line."""
    c = bpy.data.curves.new(text, "FONT")
    if inter:
        path = os.path.join(bpy.utils.system_resource("DATAFILES"), "fonts", "Inter.woff2")
        c.font = bpy.data.fonts.load(path, check_existing=True)
    c.body, c.size, c.offset, c.shear, c.align_x, c.align_y = text, size, bold * size, lean, "CENTER", "CENTER"
    c.materials.append(mat)
    o = bpy.data.objects.new("writing", c)
    bpy.context.collection.objects.link(o)
    r, u = np.array(right, float), np.array(up, float)
    r /= np.linalg.norm(r)
    n = np.cross(r, u)
    n /= np.linalg.norm(n)
    u = np.cross(n, r)
    o.matrix_world = Matrix([[r[i], u[i], n[i], at[i] + n[i] * lift] for i in range(3)] + [[0, 0, 0, 1]])
    o["writing"] = True
    return o


def sign(size, mat, at, right, up):
    """The sign of the WB: the letters between two slanting bars. `size` is the height of the letters."""
    r, u = np.array(right, float), np.array(up, float)
    r, u = r / np.linalg.norm(r), u / np.linalg.norm(u)
    n = np.cross(r, u)
    out = [writing("WB", size * 1.37, mat, at, right, up, bold=0.03)]
    for a in (-1, 1):
        c = a * size * 1.34
        quad = [(c - 0.27 * size, -0.5 * size), (c + 0.03 * size, -0.5 * size), (c + 0.27 * size, 0.5 * size), (c - 0.03 * size, 0.5 * size)]
        me = bpy.data.meshes.new("bar")
        me.from_pydata([tuple(np.array(at) + r * x + u * y + n * 0.004) for x, y in quad], [], [(0, 1, 2, 3)])
        me.materials.append(mat)
        o = bpy.data.objects.new("bar", me)
        bpy.context.collection.objects.link(o)
        out.append(o)
    return out


# ---- The camera

def rotation(yaw, pitch, roll):
    """World to camera (right, down, forwards). Yaw 0 looks along +Y, positive turns to the left; positive pitch looks down."""
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    f = np.array([-sy * cp, cy * cp, -sp])
    r = np.array([cy, sy, 0.0])
    d = np.cross(f, r)
    return np.array([r * cr + d * sr, d * cr - r * sr, f])


def project(p, points):
    """p: x, y, z of the camera, yaw, pitch, roll, the focal length in metres of the wall. Gives (right, up) in metres of the wall."""
    q = (np.asarray(points, float) - p[:3]) @ rotation(*p[3:6]).T
    d = np.maximum(q[:, 2:], 0.05)
    return q[:, :2] / d * (p[6], -p[6])


def on_model(points, side):
    """Fills in the coordinate that is None: the first place on the model seen from the front (y), or from the side of the viewer (x)."""
    bpy.context.view_layer.update()
    graph, out = bpy.context.evaluated_depsgraph_get(), []
    for (x, y, z), wall in points:
        if y == "far":
            y = math.nan
        elif x is None or y is None:
            start, way = ((x, -40, z), (0, 1, 0)) if y is None else ((side * 40, y, z), (-side, 0, 0))
            hit, at, *_ = bpy.context.scene.ray_cast(graph, start, way)
            if not hit:
                raise ValueError(f"Nothing of the model at {(x, y, z)}")
            x, y, z = at
        out.append(((x, y, z), wall))
    return out


def shorten(points, start, factor):
    """Makes everything behind y = start shorter, as the drawing on the real locomotive does with a long coach. Gives the places on the shorter model."""
    def y(v):
        return v if v < start else start + (v - start) * factor

    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        if o.data.users > 1:
            o.data = o.data.copy()
        m, back = o.matrix_world.copy(), o.matrix_world.inverted()
        for v in o.data.vertices:
            q = m @ v.co
            q.y = y(q.y)
            v.co = back @ q
        o.data.update()
    return [((p[0], y(p[1]), p[2]), wall) for p, wall in points]


def fit(points, window, say=True):
    """Finds the camera that puts the places where they belong. points: [((x, y, z), (u, z of the wall)), ...], at least 6 and not in one plane.
    Places with "far" for y are all equally far back on the vehicle, nobody knows how far: they only show how the long lines run."""
    X = np.array([a for a, _ in points], float)
    far = np.isnan(X[:, 1])
    middle = np.array([(window[0] + window[2]) / 2, (window[1] + window[3]) / 2])
    U = np.array([b for _, b in points], float) - middle
    side = 1 if window[0] < 0 else -1  # the side of the vehicle that is seen

    def seen(p):
        q = X.copy()
        q[far, 1] = p[7]
        return project(p, q)

    def miss(p):
        # Without points that call for it, the camera stays level and at a usual distance.
        return np.concatenate([(seen(p) - U).ravel(), [0.02 * p[5], 0.002 * (p[4] - 0.05), 0.0005 * p[7]]])

    best = None
    for away in (7, 11, 18, 30):
        for yaw in (0.25, 0.5, 0.8):
            p = np.array([side * math.sin(yaw) * away, -9 - math.cos(yaw) * away, 3.0, side * yaw, 0.05, 0.0, away * 0.3, 0.0])
            damp, e = 1e-3, miss(p)
            for _ in range(200):
                J = np.stack([(miss(p + h) - e) / 1e-5 for h in np.eye(8) * 1e-5], 1)
                A = J.T @ J
                step = np.linalg.lstsq(A + damp * np.diag(np.diag(A) + 1e-9), -J.T @ e, rcond=None)[0]
                f = miss(p + step)
                if f @ f < e @ e:
                    done = e @ e - f @ f < 1e-13
                    p, e, damp = p + step, f, damp / 3
                    if done:
                        break
                else:
                    damp *= 4
                    if damp > 1e8:
                        break
            if p[6] > 0 and (best is None or e @ e < best[1]):
                best = p, e @ e
    p = best[0]
    if say:
        off = np.linalg.norm(seen(p) - U, axis=1) * 1000
        print("CAMERA at", p[:3].round(2), "yaw, pitch, roll", np.degrees(p[3:6]).round(1), "focal length", p[6].round(3), *(("far is at", p[7].round(1)) if far.any() else ()))
        print("OFF by mm on the wall:", " ".join(f"{k:.0f}" for k in off))
    return p


def camera(p, window, mirrored):
    c = bpy.data.cameras.new("camera")
    o = bpy.data.objects.new("camera", c)
    bpy.context.collection.objects.link(o)
    r, at = rotation(*p[3:6]), np.array(p[:3])
    if mirrored:
        # The same place on the other side of the train. "Right" is turned around once more, so that the picture is the mirror image.
        r, at = r * (-1, 1, 1) * [[-1], [1], [1]], at * (-1, 1, 1)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = r[0], -r[1], -r[2], at
    o.matrix_world = Matrix(m)
    wide = window[2] - window[0]
    c.sensor_fit, c.sensor_width, c.lens = "HORIZONTAL", 36, p[6] / wide * 36
    c.clip_start, c.clip_end = 0.1, 300
    bpy.context.scene.camera = o
    return o, np.degrees(math.atan2(-r[2][0], r[2][1]))


# ---- The picture

def light(yaw, side):
    """The same light for all of them, seen from the camera: soft from everywhere, and a sun from above behind the viewer that favours the front."""
    s = bpy.context.scene
    w = s.world = bpy.data.worlds.new("studio")
    w.use_nodes = True
    n = w.node_tree.nodes["Background"].inputs
    n[0].default_value, n[1].default_value = (0.95, 0.97, 1.0, 1), 0.55
    for turn, height, power, soft in ((-22, 42, 2.0, 12), (62, 28, 1.7, 30)):
        d = bpy.data.lights.new("sun", "SUN")
        d.energy, d.angle = power, math.radians(soft)
        o = bpy.data.objects.new("sun", d)
        o.rotation_euler = (math.radians(90 - height), 0, math.radians(yaw + side * turn))
        bpy.context.collection.objects.link(o)


def shadow(half=1.42, front=-8.7, back=9.5):
    """The flat brown shade on the ground of the pictures of then."""
    m = material("shade", "#5a4a2e", 1.0)
    t = m.node_tree
    t.nodes.clear()
    e, clear, mix, out = (t.nodes.new(k) for k in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    e.inputs[0].default_value, mix.inputs[0].default_value = (*linear("#4a3b22"), 1), 0.62
    t.links.new(clear.outputs[0], mix.inputs[1])
    t.links.new(e.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    me = bpy.data.meshes.new("shade")
    me.from_pydata([(-half, front, 0), (half, front, 0), (half, back, 0), (-half, back, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    o = bpy.data.objects.new("shade", me)
    bpy.context.collection.objects.link(o)
    return o


def shapes():
    """A material that shows directions and distances instead of colours, to find the edges."""
    m = bpy.data.materials.new("shapes")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    new = t.nodes.new
    g, v, c, e, out = new("ShaderNodeNewGeometry"), new("ShaderNodeVectorTransform"), new("ShaderNodeCombineXYZ"), new("ShaderNodeEmission"), new("ShaderNodeOutputMaterial")
    d, s = new("ShaderNodeCameraData"), new("ShaderNodeSeparateXYZ")
    v.vector_type, v.convert_from, v.convert_to = "NORMAL", "WORLD", "CAMERA"
    t.links.new(g.outputs["Normal"], v.inputs[0])
    t.links.new(v.outputs[0], s.inputs[0])
    t.links.new(s.outputs[0], c.inputs[0])
    t.links.new(s.outputs[1], c.inputs[1])
    t.links.new(d.outputs["View Z Depth"], c.inputs[2])
    t.links.new(c.outputs[0], e.inputs[0])
    t.links.new(e.outputs[0], out.inputs[0])
    return m


def pixels(path):
    i = bpy.data.images.load(path)
    i.colorspace_settings.name = "Non-Color"
    a = np.empty(len(i.pixels), np.float32)
    i.pixels.foreach_get(a)
    a = a.reshape(i.size[1], i.size[0], 4)
    bpy.data.images.remove(i)
    os.remove(path)
    return a


def blur(a, r):
    x = np.arange(-int(3 * r + 1), int(3 * r + 1) + 1)
    k = np.exp(-(x / r) ** 2 / 2)
    k /= k.sum()
    for axis in (0, 1):
        a = np.apply_along_axis(lambda q: np.convolve(q, k, "same"), axis, a)
    return a


def edges(a, solid):
    """Lines where one part is before another, thinner ones where a surface bends sharply. 0 to 1."""
    x, y, z = np.moveaxis(a[..., :3], -1, 0)
    z = np.where(solid, z, 200.0)
    # The second difference: a surface that runs away from the viewer has none.
    jump = sum(np.abs(np.roll(z, 1, k) + np.roll(z, -1, k) - 2 * z) for k in (0, 1))
    bend = sum(np.abs(np.roll(q, 1, k) - q) for q in (x, y) for k in (0, 1)) * solid
    out = np.maximum(np.clip((jump / z - 0.004) / 0.012, 0, 1), 0.55 * np.clip((bend - 0.35) / 0.5, 0, 1))
    out[[0, -1]] = out[:, [0, -1]] = 0  # np.roll goes round to the other side there
    return out


def render(name, points, folder, quick=False, lines=0.62, shorter=None):
    """Both pictures. `shorter`: from which y on the model is made shorter, and to which part of its length. The writing on the model has to be readable from both, so its middle belongs on the middle of the front."""
    s, window = bpy.context.scene, WINDOWS[name]
    points = on_model(points, 1 if window[0] < 0 else -1)
    p = fit(shorten(points, *shorter) if shorter else points, window)
    if name in SHADOW:  # under the train, a little ahead of its first wheels
        shadow()
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 16 if quick else 64
    s.eevee.use_raytracing = True
    s.render.film_transparent = True
    s.view_settings.view_transform = "Standard"
    k = 1 if quick else 2
    s.render.resolution_x, s.render.resolution_y = (round((window[i + 2] - window[i]) * SCALE) * k for i in (0, 1))
    override = shapes()
    os.makedirs(folder, exist_ok=True)
    for which in ("right",) if quick else ("right", "left"):
        for o in [o for o in bpy.data.objects if o.type in ("LIGHT", "CAMERA")]:
            bpy.data.objects.remove(o)
        _, yaw = camera(p, window, which == "left")
        light(yaw, (1 if window[0] < 0 else -1) * (-1 if which == "left" else 1))
        path = os.path.join(folder, f"{name}-{which}")
        f = s.render.image_settings
        f.file_format, f.color_mode, f.color_depth, s.render.filepath = "PNG", "RGBA", "16", path + "-colour.png"
        bpy.ops.render.render(write_still=True)
        # Once more for the lines, without the shade on the ground, letters and signs
        hidden = [o for o in bpy.data.objects if o.name.startswith(("shade", "writing", "bar", "flat"))]
        for o in hidden:
            o.hide_render = True
        s.view_layers[0].material_override, s.view_settings.view_transform = override, "Raw"
        f.file_format, f.color_depth, s.render.filepath = "OPEN_EXR", "32", path + "-shapes.exr"
        samples, s.eevee.taa_render_samples = s.eevee.taa_render_samples, 1
        bpy.ops.render.render(write_still=True)
        s.eevee.taa_render_samples = samples
        s.view_layers[0].material_override, s.view_settings.view_transform = None, "Standard"
        for o in hidden:
            o.hide_render = False
        a, b = pixels(path + "-colour.png"), pixels(path + "-shapes.exr")
        line = np.clip(blur(edges(b, b[..., 3] > 0.5), 0.8 * k) * 2.2, 0, 1) * lines
        colour, alpha = a[..., :3], a[..., 3]
        colour = colour * (1 - line[..., None]) + np.array((0.12, 0.13, 0.15)) * line[..., None]
        alpha = np.maximum(alpha, line)
        h, w = alpha.shape[0] // k, alpha.shape[1] // k
        # Smaller, with the colour of clear pixels left out
        fold = lambda q: q[:h * k, :w * k].reshape(h, k, w, k, -1).mean((1, 3))
        alpha2 = fold(alpha[..., None])
        out = np.concatenate([fold(colour * alpha[..., None]) / np.maximum(alpha2, 1e-6), alpha2], 2).astype(np.float32)
        i = bpy.data.images.new("out", w, h, alpha=True)
        i.pixels.foreach_set(np.clip(out, 0, 1).ravel())
        i.filepath_raw, i.file_format = path + ".png", "PNG"
        i.save()
        bpy.data.images.remove(i)
        print("SAVED", path + ".png", w, h)


def main(name, build, points, shorter=None):
    folder, *rest = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    if "keep" in rest:  # to look at the model
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.abspath(folder), name + ".blend"))
    render(name, points, os.path.abspath(folder), "quick" in rest, shorter=shorter)
