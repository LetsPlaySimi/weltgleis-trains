# Class 245: how the model is made

The model is not drawn by hand: these scripts for Blender 5.1 make it. They need nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- /tmp/class-245
cp /tmp/class-245/model.glb ../../vehicles/class-245/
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
| `scene.py` | Materials and Blender objects |
| `shapes.py` | Surfaces with holes, tubes, springs and so on |
| `sheet.py` | For the black panels of the cab, not used yet |

## Version

The four-engine version for passenger trains, as built from 2012 on. Class 193 was the starting point for the scripts, not for the shapes.

## What is measured and what is estimated

Length, bogies, wheels and height are published. The outline of the sides and the roof follows the drawing in the rescue sheet of the
locomotive, and the front follows photos: the camera of three photos was calculated from known points, and the model rendered from the same place.

The roof was measured in a photo from a bridge in the same way; what lies on its ridge is good to 10 or 20 cm only.

Estimates, because no photo or drawing showed them: the inner side of the bogies, and the equipment between fuel tank and bogies as seen
from below. The room behind the windows is only a stand-in until the cab is made.
