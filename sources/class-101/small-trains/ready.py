"""Three of the six trains are vehicles of this repository: the class 101 and the driving trailers of both Intercity trains, in their liveries."""
import os

import bpy
import frame
from mathutils import Matrix

VEHICLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 3, "vehicles")
INSIDE = ("cab_", "room", "inside", "milk", "lever_", "button_", "lamp_", "lamps", "switch_", "needle_", "screen_", "hand_", "knob_", "pedal_", "main_key", "lock_key", "breaker_", "ccd_", "driver_eye")


def new_glass(panes):
    """Puts the panes of the small trains in place of the clear ones."""
    m = frame.glass("panes", *panes)
    for o in bpy.data.objects:
        for slot in o.material_slots:
            if slot.material and slot.material.name.split(".")[0] in ("glass", "clear"):
                slot.material = m


def vehicle(name, livery, panes, forwards=0.0):
    """Loads a model and puts the pictures of the livery on it. `panes` are the colours and heights for `frame.glass`."""
    bpy.ops.import_scene.gltf(filepath=os.path.join(VEHICLES, name, "model.glb"))
    folder = os.path.join(VEHICLES, name, "liveries", livery, "textures")
    for f in os.listdir(folder):
        for i in bpy.data.images:
            if i.name.split(".")[0] == os.path.splitext(f)[0]:
                i.unpack(method="REMOVE") if i.packed_file else None
                i.source, i.filepath = "FILE", os.path.join(folder, f)
                i.reload()
    for o in list(bpy.data.objects):
        if o.name.startswith(INSIDE):
            bpy.data.objects.remove(o)
        elif o.parent is None and forwards:
            o.matrix_world = Matrix.Translation((0, -forwards, 0)) @ o.matrix_world
    new_glass(panes)
    bpy.context.view_layer.update()
    lo = [min((o.matrix_world @ v.co)[k] for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices) for k in range(3)]
    print("LOADED", name, "front at", round(lo[1], 2), "lowest", round(lo[2], 2))
