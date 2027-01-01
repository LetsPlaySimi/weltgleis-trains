# Class 620: how the models are made

The class 620 is a diesel train with three cars. In the game, each car is a vehicle of its own:

| Vehicle | Car | Engines | Driven bogies |
| --- | --- | --- | --- |
| `class-620-a` | Driving car A with first class | 1, near the front | front |
| `class-621` | Middle car C | 1 | rear |
| `class-620-b` | Driving car B | 2 | both |

Put the cars into the train in this sequence: `class-620-a`, `class-621`, `class-620-b`. Turn the last car around, so that its cab is at the end of
the train.

One set of scripts makes all three cars. The scripts need Blender 5.1 and no other software. Their structure comes from
[../intercity-2](../intercity-2/README.md).

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- a /tmp/a
cp /tmp/a/model.glb ../../vehicles/class-620-a/
blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles
python3 displays.py ../../vehicles/class-620-a/cab.json ../../vehicles/class-620-b/cab.json
```

Do the same with `c` for `class-621` and with `b` for `class-620-b`. One build is approximately two and a half minutes long for the middle car and
five minutes long for a driving car. If you write `quick` at the end, the build is a few seconds long, but the model has no baked shadows and there is
no `model.glb`.

| File | Content |
| --- | --- |
| `measures.py` | The measures and their sources |
| `section.py` | The cross-section of the body |
| `hood.py` | The shape of the front hood, its windscreen and its side windows |
| `front.py` | Lamps, display, wiper, coupler and snow plow |
| `cab.py` | The desk of the driver with its panels, levers, switches, gauges and lamps |
| `room.py` | The cab around the desk: lining, windows from inside, blind, cupboards, ceiling, rear wall and seat |
| `displays.py` | Writes `cab.json`: what the controls do and what the displays show, with the German texts |
| `shell.py` | Walls with windows and doors, end wall with bellows, and the covers below the floor |
| `roof.py` | Air conditioning, exhausts and vents. Their places are different on each car |
| `bogie.py` | Bogie and wheelset, with and without a gearbox |
| `interior.py` | What you see through the windows |
| `textures.py` | Where each face is in `paint.png`, the joints, the baked shadows, and the fine textures |
| `scene.py`, `shapes.py`, `sheet.py` | Materials and Blender objects, shapes, text, signs, and the picture for the panels of the cab |
| `liveries.py` | Paints the livery for all three cars |
| `build.py` | Puts all parts together, bakes the textures and writes `model.glb` |

## The front hood

Each horizontal cut through the hood is a smooth curve through ten nodes (`hood.cut`). The nodes come from two measured curves: one at the height of the
coupler and one at the height of the roof. The windscreen ends at node 2, and the red strip beside it ends at node 3. The surface bends most between
the nodes 2 and 4.5. There, it is a regular net, because triangles of any shape caused waves in the reflections.

## The livery

`wb-traffic-red` is red with a white band, a gray skirt, light doors, and a white line above the windows. The line is yellow at the first class.
The railway WB, its sign and the vehicle numbers are invented. The check digits are correct. The masses and lengths on the skirt are the values from
`physics.json`.

## The displays

`sign_front` is behind the windscreen and `sign_side` is behind a window between the doors. The size of `sign_front` was measured in a photo. The number
of its lights, and the size and the lights of `sign_side`, are estimates.

## The cab

No photo of the cab of the class 620 was found. The desk comes from six photos of the LINT 54, which is the shorter sister of this train. That both trains
have the same desk is an estimate. Two photos of the class 620 from outside agree with it: they show the same blue cover behind the windscreen.

The photos belong to DT5 Online, and all rights are reserved. They are not in this repository, and no texture contains a piece of them.
Their addresses are in `cab.py`.

- **Measured in the photos:** the panels, all controls on them, the levers, the cover, the pillar with its lamp, the side window, and the box at the right.
  The cameras were calculated from 60 places. The error on the panels is approximately 2 mm. The height of the desk in the vehicle has an error of
  approximately 5 cm.
- **Estimates:** the left side of the cab, the rear wall, the floor, the seat, the space for the feet, and the pages of all displays. In the photos, the
  displays are off.
- **Chosen for the mouse:** how far the two levers turn. Seen from the eyes of the driver, a lever that leans forward by more than approximately
  15 degrees goes down on the screen again. Then the mouse cannot pull it to its end.
- **Different from the photos:** the labels have no names of railways or manufacturers. The switch for the train protection of one railway is absent. The
  blind is higher than in the photo, because the driver must see the signals.

These controls operate the train:

| Part | Function |
| --- | --- |
| `lock_key`, `switch_key` | Put the key in, and turn it |
| `switch_direction` | Forwards, neutral, backwards |
| `lever_power` | Traction to the front, retarder to the rear |
| `lever_brake` | Train brake |
| `button_stop` | Emergency brake |
| `button_parking_on`, `button_parking_off` | Parking brake |
| `switch_sand` | Sand |
| `switch_brake_test` | Lights all lamps (lamp test) |

The simulation has no doors, no train protection, no lights and no data for each engine. The controls for these systems move, and their names end
with "(not simulated yet)". The lamps of these systems light only during the lamp test. The red needle on the right gauge shows the main reservoir in the
real train. It stays at 0, because the simulation has no value for it. Both needles on the left gauge show the same value, because the simulation
has only one brake cylinder for each vehicle.

## What is measured and what is not

- **From data:** the length of the train, width, height, floor heights, wheelbase, engine power, and the mass of the full train.
- **Measured in the drawing and in three photos:** windows, doors, pivots, wheels, the front, the cross-section, and the equipment on the roof. The cameras
  of the photos were calculated from known places. The error is approximately 3 cm.
- **Estimates:** the depth of the parts of the bogie, the parts below the floor, the places of the seats, how the mass is
  divided between the cars, and all values without a number in `physics.json`.

## What is missing

- The real train has bogies with parts that are different from car to car. Here, the bogies are equal apart from the gearbox, guards and sand pipes.
