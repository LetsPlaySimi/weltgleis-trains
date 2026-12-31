# Class 101: how the model is made

The model is not drawn by hand: these scripts for Blender 5.1 make it. They need nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- /tmp/class-101
cp /tmp/class-101/model.glb ../../vehicles/class-101/
python3 displays.py ../../vehicles/class-101/cab.json
```

This takes about five minutes; with `quick` at the end a few seconds, but without textures. The folder then also has `class-101.blend` to look at.

| File | Content |
| --- | --- |
| `measures.py` | The measures and where they are from |
| `body.py` | Front, sides, skirt, doors, windows, lamps, roof of the cabs |
| `ends.py` | Buffers, coupling, hoses, wipers, what hangs under the floor |
| `bogie.py` | Bogie and wheelset |
| `roof.py` | Slopes with the air inlets, covers, pantographs, high voltage equipment, horns |
| `cab.py` | The desk of the driver with its instruments, levers and displays. The cab at the rear is a copy |
| `room.py` | The room around it: lining, doors, side panels, the wall behind the driver, seats |
| `liveries.py` | Paints `textures/paint.png` of the three liveries |
| `small-trains/` | The six trains on the livery `wb-55-years-ic`, see below |
| `kit.py` | Tools for the cab: places on slanted panels, buttons, screws, handles, cushions; mostly those of the class 193 |
| `displays.py` | Writes `cab.json`: what the controls do, what instruments and displays show, with the German texts |
| `textures.py` | Where everything is in `paint.png`, shadows, repeating textures |
| `scene.py` | Materials and Blender objects |
| `shapes.py`, `sheet.py` | Surfaces with holes, tubes, springs, and the picture with all panels and signs: nearly the same as for the class 193 |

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

## The cab

The desk is measured in one picture from the seat of the driver, a still of a video on Wikimedia Commons ([6] in `measures.py`). The edges of
the windscreens, whose places are known from the body, gave the place and the angle of its camera; the two screens of 10.4 inches gave the
scale. Seen from the same place the model covers the photo within a few centimetres. Colours are from the other photos there, because that one
was taken in warm light. What each switch is for comes from the driver's manual of another simulator, of which no picture or model was used.

Estimates: the wall behind the driver with its black panel, the doors from inside, the ceiling, the second seat, the place of the switches
below the desk, and how far the levers turn. The fuses of the real locomotive are in the machine room, so there are none in the cab.

Where the simulation is simpler than the locomotive:

- It has one value for traction and electric brake. The two levers for them share it: each goes over its half.
- One force for the whole locomotive. The display shows a quarter of it for each of the four motors.
- One pressure for the brake cylinders, which both needles show.
- The key of the driver's brake valve is the key that the cab is started with. In reality the lever for the direction is taken out as well.
- The lever at the slanted walls sets the traction directly; its place "SB" for emergency braking does nothing.

There is nothing yet for train protection, main switch, pantograph, lights, doors, horn, main air reservoir, battery and line voltage. Their
switches move, are named "(not simulated yet)", their fields stay empty and their needles at zero. The lamps shine only for the electric
brake and while they are tested with "Prüftaster Lampen".

## The liveries

`liveries.py` paints them after the layout in `textures.py`. Colours are drawn with fields, as for the class 193. Only the division of the colours
follows real locomotives. The railway WB, its sign and the numbers are invented; the numbers are above 145, the last one that was built.

| Livery | After | What is different |
| --- | --- | --- |
| `wb-traffic-red` | The usual red, "101 009 Intercity.jpg" and "101 001-6 E-Lok.jpg" on Wikimedia Commons | Sign and number |
| `wb-intercity` | 101 013, painted in 2021 like the coaches of the Intercity trains: [photo](http://www.ulmereisenbahnen.de/fotos/101-110_101-013_2026-10-10_OerlingerTal_IC1971.htm) of its rear end. The frame is light, only the skirt and the lower part of the aprons are dark | Signs on side and front, their places are estimates |
| `wb-55-years-ic` | 101 110, painted in 2026 for 55 years of Intercity trains: the same page, and pictures of models of it | "IC" for the whole word, no signs of sponsors, and the six small trains are drawn from models of our own |

### The small trains

The real locomotive shows three trains of then and three of today on each side, one side being the mirror image of the other. They are the same as
on its livery for 50 years (2021 to 2026), of which there are more photos.

| Script | Train | Model |
| --- | --- | --- |
| `class_103.py` | Class 103 in beige and wine red, the locomotive of the first Intercity trains | made here, only what is seen |
| `class_120.py` | Class 120 in orient red with the white bib, from 1987 on | made here, only what is seen |
| `class_101.py` | Class 101 in traffic red | `vehicles/class-101` |
| `ic_trailer.py` | Driving trailer of the Intercity 1 coaches | `vehicles/ic-driving-trailer` |
| `ic2_trailer.py` | Driving trailer of the double-deck Intercity 2 | `vehicles/intercity-2-driving-trailer` |
| `ic2_kiss.py` | Intercity 2 by Stadler, the multiple unit "KISS" | made here, only what is seen |

Each script makes the model and calls `frame.py`, which has the light, the lines and the camera for all of them. The camera is calculated from places on
the model and from where they are on the wall, measured in a straightened picture of the livery. No picture of the real livery is used otherwise.

```bash
cd small-trains
for t in class_103 class_120 class_101 ic_trailer ic2_trailer ic2_kiss; do
    blender --background --factory-startup --python-exit-code 1 --python $t.py -- pictures
done
```

This draws the twelve pictures again that `liveries.py` puts on the locomotive: with twice as many pixels as its texture has, and one for each side, so
that numbers and signs can be read on both.

The shades are estimates by eye. The roof is painted darker than it looks on photos, because the sun of the game makes it lighter.
