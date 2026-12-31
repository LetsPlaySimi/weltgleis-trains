# Class 101: how the model is made

The model is not drawn by hand: these scripts for Blender 5.1 make it. They need nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- /tmp/class-101
cp /tmp/class-101/model.glb ../../vehicles/class-101/
```

This takes about five minutes; with `quick` at the end a few seconds, but without textures. The folder then also has `class-101.blend` to look at.

| File | Content |
| --- | --- |
| `measures.py` | The measures and where they are from |
| `body.py` | Front, sides, skirt, doors, windows, lamps, roof of the cabs |
| `ends.py` | Buffers, coupling, hoses, wipers, what hangs under the floor |
| `bogie.py` | Bogie and wheelset |
| `roof.py` | Slopes with the air inlets, covers, pantographs, high voltage equipment, horns |
| `textures.py` | Where everything is in `paint.png`, shadows, repeating textures |
| `scene.py` | Materials and Blender objects |
| `shapes.py`, `sheet.py` | Surfaces with holes, tubes, springs, small signs: the same as for the class 193 |

## Where the shape is from

Length, bogies and wheels are in `physics.json` with their sources. The outline was measured in the drawing of the public rescue sheet and then
corrected after photos on Wikimedia Commons, above all one taken square to the side; `measures.py` names them. Where the drawing (2008) and
the photos differ, as with the air inlets, the photos count. No photo is used as a texture.

Estimates, because no photo shows them well:

- the arrangement of the high voltage equipment between the covers on the roof,
- transformer, air tanks and boxes under the floor,
- the inner side of the bogies and what is behind the skirt,
- all depths, such as those of the steps and the lamps.

One pantograph, the one at the rear, is up at 5.5 m, the height of the wire in the game.
