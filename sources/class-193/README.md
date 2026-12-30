# Class 193: how the model is made

The model is not drawn by hand: these scripts for Blender 5.1 make it. They need nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- /tmp/class-193
cp /tmp/class-193/model.glb ../../vehicles/class-193/
python3 displays.py ../../vehicles/class-193/cab.json
```

This takes about six minutes; with `quick` at the end a few seconds, but without textures. The folder then also has `class-193.blend` to look at.

| File | Content |
| --- | --- |
| `measures.py` | The measures and where they are from |
| `body.py` | Front, sides, doors, windows, lamps, roof of the cabs |
| `cab.py` | The desk of the cab with its levers and buttons. The cab at the rear is a copy |
| `room.py` | The room around it: lining, doors with the panels beside them, the wall to the machine room, seats |
| `sheet.py` | Draws the black panels of the cab with their signs, and how rough and high everything on them is |
| `displays.py` | Writes `cab.json`: what the controls do and what the displays show, with the German texts |
| `ends.py` | Buffers, coupling, hoses, wipers, steps, what hangs under the floor |
| `bogie.py` | Bogie and wheelset |
| `roof.py` | Roof, pantographs and high voltage equipment |
| `textures.py` | Where everything is in `paint.png`, shadows, the fine textures of the cab |
| `scene.py` | Materials and Blender objects |
| `shapes.py` | Surfaces with holes, tubes, springs and so on |

## Version

The multi-system version with four pantographs, because most of the railways that the liveries stand for run this one. One pantograph of the rear half is up, at 5.5 m, the height of the wire in the game.

## The cab

Desk, doors, seats and the panels beside the doors follow photos of real ones; the sizes are estimated from the displays, which have 10.4 inches. Names of makers are left out. No photo of the wall behind the driver was found. What is on the black panel there (fuses, parking brake, battery, the switches that cut out LZB, PZB and Sifa) is known from a picture in a guide for another simulator; its measures, the cupboards and the door to the machine room are estimates.

At the start the key is out: a click on the lock inserts it, a click on the key turns it, and only then a direction can be chosen. The levers beside the doors work too, so one can drive while looking out of the window.

The surfaces are fine textures that repeat, all of them calculated in `textures.py`; the shadows of the whole room are in the second UV map.

What the simulation does not have yet (train protection, main switch, pantographs, lights, horn, doors, line voltage) has its switches and its fields on the displays, but the switches only move and the fields stay empty. The scale for the electric brake goes to 240 kN, as strong as the brake in `physics.json`; in the photos it ends at 140 kN.

The displays are in English. A livery with `"language": "de"` or `"cs"` has them in German or Czech; more languages belong into `displays.py`.

## Painting it

`paint-layout.png` shows the texture `paint.png`, 4096 x 4096 pixels: the left side, the right side (both upright, so that writing is not mirrored), the roof, the front and the rear. The sides have 221 pixels for a metre, the ends 620.

| Row | Starts at pixel | In it |
| --- | --- | --- |
| 1 | 8 | Left side, front on the left |
| 2 | 716 | Right side, front on the right |
| 3 | 1696 (its middle line) | Roof from above, front on the left |
| 4 | 1996 | Front (middle line at column 712) and rear (at 2140), each up to the edge of the roof |

`liveries.py` paints the five liveries after this layout, each with one function. A new one is a new function there, and a folder with a
`livery.json`:

```
blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles/class-193/liveries [id]
```

The railways are invented, with their names, signs and numbers; only the colours remind of real ones. No logo and no lettering is copied.
The number on the frame ends with the check digit of the UIC, and the weights beside it are those in `physics.json`. The writing is in
Inter, which comes with Blender (SIL Open Font License), and FLEXI-TRAIN and GLEISPOOL in the font built into Blender.

Everything is painted clean, also the faces of the buffers in the model: the game adds dirt, grease and scratches, as much as `wear` in the `livery.json` says.

`language` in the `livery.json` chooses the language of the screens: `de` or `cs`, with the words in `displays.py`, or English without it.
