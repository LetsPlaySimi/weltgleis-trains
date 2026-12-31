# Intercity 2 coaches: how the models are made

Three vehicles from one set of scripts: the coaches of the first (`intercity-2-coach-first`) and the second class
(`intercity-2-coach-second`), which are the same outside, and the driving trailer (`intercity-2-driving-trailer`). The scripts grew out of
those in [../double-deck](../double-deck/README.md) and need Blender 5.1 and nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- first /tmp/first
cp /tmp/first/model.glb ../../vehicles/intercity-2-coach-first/
python3 displays.py ../../vehicles/intercity-2-driving-trailer/cab.json
blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles
```

The same with `second` and `trailer`. The coaches take about two minutes each, the driving trailer five; with `quick` at the end a few seconds, but without baked shadows.

A real train has a locomotive, a coach of the first class beside it, three of the second class, and the driving trailer.

| File | Content |
| --- | --- |
| `measures.py` | The measures and where they are from |
| `shell.py` | Walls with windows and doors, the folding steps, roof, end wall, the tub between the bogies |
| `nose.py` | The front of the driving trailer |
| `interior.py` | Both decks, stairs, seats of both classes: what is seen through the windows |
| `ends.py` | Buffers, coupling, hoses, sockets, and the boxes behind the bogies |
| `bogie.py` | Bogie and wheelset, and what greases the first axle of the driving trailer |
| `textures.py` | Where everything is in `paint.png`, joints, shadows, the fine textures of the inside |
| `scene.py`, `shapes.py` | Materials and Blender objects; surfaces with holes, tubes, springs and so on |
| `cab.py` | The driver's desk with its displays, levers and switches |
| `room.py` | The cab around it: lining, windows from inside, the wall behind, ceiling and seat |
| `sheet.py` | Draws the picture for the panels of the cab |
| `liveries.py` | Paints the livery for all three |
| `displays.py` | Writes `cab.json`: what the controls do and what the displays show, with the German texts |

## What differs from the older double-deck coaches

- The doors of the coaches are above the bogies, with folding steps below them. The wall goes down for them there.
- Eleven windows above and ten below on both sides. The ends of the two sides differ: a wide window and cupboards on the left, small
  windows with grilles on the right.
- The front: a lip around the opening for the coupling, lamps in the corners, a step up to the roof, the bent field around the side window.
- Trapezoid buffers at all ends, three brake discs on each axle.

The cross-section, the frame of the bogies and most window sizes are the same.

## The livery

`wb-intercity` belongs to the class 101 and the older coaches with the same livery: white with a red stripe. The course of the stripe on
the driving trailer, down below the driver's window and around to the opening for the coupling, was measured in two photos. The railway,
its sign, the numbers, the seats on the boards beside the doors and the name of the driving trailer, Wolkenbrück, are invented. The
numbers have a right check digit, and the masses, lengths and brake weights on the lower edge are those in `physics.json`.

## The displays

The lit part of each display is an object of its own (`sign_side`, `sign_front`), and `signs` in `vehicle.json` says what the game writes on it.

- **At the side**, from a photo ("Intercity2-10" on Wikimedia Commons): amber lights, 144 x 24 of them 8 mm apart, the number of the train
  above the destination, both on the left. The real one also has the number of the coach with a small picture of a coach on the right.
  That is left out, because the game has no numbers for coaches yet.
- **At the front**, from three photos: the same two lines in red to orange light. That there are 144 x 28 lights is an estimate.

## What is measured and what is not

Lengths, height, width, pivots and doors are from data sheets; windows and the line of the front are from drawings and were checked in
photos. The front was measured in two photos whose cameras were calculated from known points.

No photo of the cab of this trailer was found. One from the front shows in full size through the windscreen the blue hood over the panels
with its slope and outlets, the blind, and the wall behind the driver with a door, a window and a panel; these were measured with the
calculated camera of that photo. The desk itself is that of the older trailers (one photo) and of the class 146.2 (two photos): the same
blue hood makes that likely, but it is an estimate.

More estimates: what the desk hides of the wall behind, the ceiling and the seat of the cab, how the seats are spread, the rooms behind the entrances, the stairs, how deep the parts of the bogie are, and everything under
the floor of the tub.
