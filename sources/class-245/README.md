# Class 245: how the model is made

The model is not drawn by hand: these scripts for Blender 5.1 make it. They need nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- /tmp/class-245
cp /tmp/class-245/model.glb ../../vehicles/class-245/
python3 displays.py ../../vehicles/class-245/cab.json
blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles/class-245/liveries
```

This takes about five minutes; with `quick` at the end some 20 seconds, but without textures. The folder then also has `class-245.blend` to look at.

| File | Content |
| --- | --- |
| `measures.py` | The measures and where they are from |
| `body.py` | Front, sides, doors, windows, lamps, louvres, roof of the cabs |
| `roof.py` | The three parts of the roof over the machine room: fans, exhausts, louvres |
| `ends.py` | Buffers, coupling, hoses, steps, what hangs under the floor with the fuel tank |
| `bogie.py` | Bogie and wheelset |
| `textures.py` | Where everything is in `paint.png`, shadows, the mesh of the inlets |
| `liveries.py` | Paints `textures/paint.png` of each livery |
| `scene.py` | Materials and Blender objects |
| `shapes.py` | Surfaces with holes, tubes, springs and so on |
| `cab.py` | The desk of the cab with its levers and buttons. The cab at the rear is a copy |
| `room.py` | The room around it: lining, doors, windows from inside, the wall to the machine room, seats |
| `sheet.py` | Draws the dark panels of the cab with their signs, and how rough and high everything on them is |
| `fine.py` | The fine textures of the cab, which repeat |
| `displays.py` | Writes `cab.json`: what the controls do and what the displays show, with the German texts |

## Version

The four-engine version for passenger trains, as built from 2012 on. Class 193 was the starting point for the scripts, not for the shapes.

## What is measured and what is estimated

Length, bogies, wheels and height are published. The outline of the sides and the roof follows the drawing in the rescue sheet of the
locomotive, and the front follows photos: the camera of three photos was calculated from known points, and the model rendered from the same place.

The roof was measured in a photo from a bridge in the same way; what lies on its ridge is good to 10 or 20 cm only.

Estimates, because no photo or drawing showed them: the inner side of the bogies, and the equipment between fuel tank and bogies as seen
from below.

## The cab

There is only one small picture of a cab of the class 245, in the maker's presentation. It shows the same desk as in the class 186, so the
desk was measured in a photo of that one: the size of its three displays is known, which gave the camera, and with the camera the places of all
switches, levers and edges, good to about 2 cm. The shapes of the switches, the panels beside the side windows and the left end of the desk
are from photos of the classes 146, 186 and 188. The files are named in `cab.py`. Names of makers are left out.

Estimates:

- the wall behind the driver with the cupboards, the black panel and the door to the machine room, the ceiling, and the doors from inside
- the height of the desk: its upper edge is as high as the lower edge of the windscreen
- what some switches do. In the class 186 a T-shaped switch raises the pantograph; here it starts and stops the engines. Compressor, power for
  the coaches, the key, and the yellow, white and red buttons beside the main display are assigned by likelihood
- the page of the displays about the engines

What the simulation does not have yet (single engines, fuel, train protection, lights, air conditioner) has its switches and its
fields on the displays, but the switches only move and the fields stay empty. That the doors on the left belong to the switch leaning forwards is an estimate.

In the real locomotive the levers for traction and brake spring back to a middle position and raise or lower a value. Here their place is the
value, as everywhere in the game, so the signs beside them show wedges instead of `+`, `const` and `-`.

`cab.py` moves everything that would stick out through the skin back behind it, and stops when a part is far outside.

## The signs

Above the windscreens is a sign of orange lights with line and destination in one row. `LIGHTS` in `body.py` has its place and size, 1.10 m x
0.14 m, from a photo straight from the front. As on the locomotives in Schleswig-Holstein, line and destination stand together in the middle;
on those in Bavaria and Baden-Württemberg the line is at the left and the destination begins after about a third.

Estimates: 160 x 20 lights, because the photos do not show single ones (letters of about 5 lights including the gap, and square steps in both
directions, fit to what is seen), and the shade of orange, which is different in every photo. The game writes with its own letters, which are
wider than the real ones.

The game draws the text; `signs` in `vehicle.json` says what is on it.

## The liveries

`wb-traffic-red` belongs to the invented railway WB, as for the class 193. `kuestentakt` is an invented network of trains at the coast; the
division of its colours follows locomotives in Schleswig-Holstein, but name, sign and slogan are made up. The numbers 245 061 and 245 261
are invented, too. A web search found no railway called Küstentakt; trademarks were not checked.

The meshes in front of the inlets are part of `paint.png`, so that they have the colour of the wall: `grilles` in `textures.py` draws them
over every livery.
