# Class 218: how the model is made

The model is not drawn by hand: these scripts for Blender 5.1 make it. They need nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- /tmp/class-218
cp /tmp/class-218/model.glb ../../vehicles/class-218/
python3 displays.py ../../vehicles/class-218/cab.json
blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles/class-218/liveries
```

With `quick` at the end the first one takes some seconds, but makes no textures and no `model.glb`, only `class-218.blend` to look at.

| File | Content |
| --- | --- |
| `measures.py` | The measures and where they are from |
| `body.py` | The skin: front, sides, windows, doors, lamps |
| `roof.py` | Roof, cooler, hoods of the exhausts |
| `ends.py` | Buffers, coupling, hoses, steps, plough, tank |
| `bogie.py` | Bogie and wheelset |
| `textures.py` | Where everything is in `paint.png`, shadows, slats of the inlets |
| `liveries.py` | Paints `textures/paint.png` of each livery |
| `desk.py`, `cab.py`, `room.py` | The cab: its desk, the pieces it is made of, the room around it |
| `displays.py` | Writes `cab.json`: what the controls do and what the instruments show |
| `scene.py`, `shapes.py`, `sheet.py`, `fine.py` | Tools, taken over from the class 245 |

## Version

A locomotive of the third or fourth series with a 12-cylinder engine, in the state of about 2010: two hoods of the exhausts beside each
other, slatted cooler, electric heating of the train. 218 481 is an invented number.

## What is measured and what is estimated

Length, bogies, width and wheels are published. Nearly everything on the sides was measured in a photo taken square to the side, whose
scale and perspective come from the four axles; the front in a photo taken straight from the front. They are named in `measures.py`. Good
to 3 or 4 cm.

Estimates: the lower inlets of the right side (good to about 15 cm), depth of the front between its middle and its corners, what stands
on the roof apart from its place along the vehicle, the inside of the bogies, everything between tank and bogies.

The real gearbox has two gears that are chosen while the locomotive stands. The game does not know that; `physics.json` is the fast gear
with 157 kN and 140 km/h. The figures of the hydrodynamic brake were not found and are estimates.

## The livery

`wb-traffic-red` belongs to the invented railway WB, as for the other vehicles. The division of the colours follows real locomotives; name,
sign and number are invented.

## The cab

It follows one photo, "Führerstand BR218.jpg" on Wikimedia Commons: the black desk with the handwheel for the power, the brass handle for
the direction, the leaning panel with the speed and the switches, the display for the timetable, the brake valves on the right and the
pressures between windscreen and side window. All sizes are estimates, held together by the windows. Nothing was seen of the wall behind
the driver, the ceiling and the doors from inside; they are likely ones, not the real ones. The real desk has more switches, and what
each one does was not found out: the signs beside them are assigned by likelihood.

The wheel has 15 notches: 15 is the highest number that the photo shows on its disc. The small black handle on the left is the
hydrodynamic brake; on the real locomotive the brake valve works it too.

Lights, horn, heating, the diesel engine and the train protection do not exist in the simulation yet. Their switches move, their
instruments stay at 0 and their lamps stay dark.
