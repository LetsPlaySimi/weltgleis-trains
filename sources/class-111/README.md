# Class 111: how the model is made

The model is not drawn by hand: these scripts for Blender 5.1 make it. They need nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- /tmp/class-111
cp /tmp/class-111/model.glb ../../vehicles/class-111/
python3 displays.py ../../vehicles/class-111/cab.json
blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles/class-111/liveries
```

With `quick` at the end the first one takes some seconds, but makes no textures and no `model.glb`, only `class-111.blend` to look at.

| File | Content |
| --- | --- |
| `measures.py` | The measures and where they are from |
| `body.py` | The skin: the pointed front, sides, grilles, windows, doors, lamps |
| `roof.py` | Roof, lids, pantographs, the line on the roof, horns |
| `ends.py` | Buffers, coupling, hoses, steps, plough |
| `bogie.py` | Bogie and wheelset |
| `textures.py` | Where everything is in `paint.png`, joints, shadows |
| `liveries.py` | Paints `textures/paint.png` of each livery |
| `desk.py`, `room.py` | The cab: the desk with its panels, and the room around it |
| `controls.py` | Levers, switches, displays and round instruments, most of them from the class 101 |
| `displays.py` | Writes `cab.json`: what the controls do and what the instruments and displays show |
| `kit.py`, `scene.py`, `shapes.py`, `sheet.py`, `fine.py` | Tools, taken over from the classes 101 and 218 |

## Version

One of the later locomotives with pantographs of the kind SBS 65, whose knees point outwards, in the state of about 2010. 111 481 is an
invented number: the real ones end at 111 227.

## What is measured and what is estimated

Length, bogies, width, height and wheels are published. The sides were measured in a photo that was taken nearly square to the side, the
front in one that was taken from the front. They are named in `measures.py`. Good to about 4 cm.

Estimates: how far the middle of the front stands out before its corners, the sizes of all that stands on the roof, the inside of the bogies,
everything between the bogies. The force of the electric brake was not found: 130 kN in `physics.json` is an estimate. Its power and the force
and the power for driving are published.

The rear pantograph is always up and the front one is always down; the game cannot move them yet.

## The livery

`wb-traffic-red` belongs to the invented railway WB, as for the other vehicles. The division of the colours follows real locomotives; name,
sign and number are invented.

## The cab

It follows one photo, "Führerstand Baureihe 111.jpg" on Wikimedia Commons: the green desk with five panels around the driver, from the left
line voltage and current with the train radio, the display for the timetable, force and speed with the row of lamps, the brake pressures, and
a slant on the right with the brake of the locomotive. All sizes are estimates, held together by the windows. Nothing was seen of the wall
behind the driver, the ceiling and the doors from inside: they are likely ones, not the real ones, and so is the place of the hand brake.
Some signs could not be read in the photo. What the small switches on the right of the handle with three arms do, the slanted lever on the
right and the round button beside the direction are assigned by likelihood.

To drive: insert the key on the left in front of the desk, turn it, release the hand brake on the wall behind the driver, choose a direction.

The lever for traction sets the force, as the real one does with its automatic control; the class has no automatic control of the speed (AFB)
here. The game does not know the 28 steps of the tap changer, so the force changes smoothly, and the handle with three arms only moves.

Pantograph, main switch, compressor, fans, lights, horn, wipers, doors, heating, radio, PZB and Sifa do not exist in the simulation yet, or not
as something that the cab can set. Their switches move, and their lamps light up only in the lamp test. Line voltage, current and the main
air reservoir are not simulated either: their needles stay at 0.
