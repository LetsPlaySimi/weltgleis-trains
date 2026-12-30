# Class 193: how the model is made

The model is not drawn by hand: these scripts for Blender 5.1 make it. They need nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- /tmp/class-193
cp /tmp/class-193/model.glb ../../vehicles/class-193/
```

This takes about five minutes; with `quick` at the end a few seconds, but without textures. The folder then also has `class-193.blend` to look at.

| File | Content |
| --- | --- |
| `measures.py` | The measures and where they are from |
| `body.py` | Front, sides, doors, windows, lamps, roof of the cabs, a simple inside |
| `ends.py` | Buffers, coupling, hoses, wipers, steps, what hangs under the floor |
| `bogie.py` | Bogie and wheelset |
| `roof.py` | Roof, pantographs and high voltage equipment |
| `textures.py` | Where everything is in `paint.png`, dirt, shadows |
| `scene.py` | Materials and Blender objects |
| `shapes.py` | Surfaces with holes, tubes, springs and so on |

## Version

The multi-system version with four pantographs, because most of the railways that the liveries stand for run this one. One pantograph of the rear half is up, at 5.5 m, the height of the wire in the game.

## Painting it

`paint-layout.png` shows the texture `paint.png`, 4096 x 4096 pixels: the left side, the right side (both upright, so that writing is not mirrored), the roof, the front and the rear. The sides have 221 pixels for a metre, the ends 620.

| Row | Starts at pixel | In it |
| --- | --- | --- |
| 1 | 8 | Left side, front on the left |
| 2 | 716 | Right side, front on the right |
| 3 | 1696 (its middle line) | Roof from above, front on the left |
| 4 | 1996 | Front (middle line at column 712) and rear (at 2140), each up to the edge of the roof |
