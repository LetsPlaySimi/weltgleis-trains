# Intercity 2 coaches: how the models are made

Three vehicles from one set of scripts: the coaches of the first (`intercity-2-coach-first`) and the second class
(`intercity-2-coach-second`), which are the same outside, and the driving trailer (`intercity-2-driving-trailer`). The scripts grew out of
those in [../double-deck](../double-deck/README.md) and need Blender 5.1 and nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- first /tmp/first
cp /tmp/first/model.glb ../../vehicles/intercity-2-coach-first/
```

The same with `second` and `trailer`. Each takes about three minutes; with `quick` at the end a few seconds, but without baked shadows.

A real train has a locomotive, a coach of the first class beside it, three of the second class, and the driving trailer.

| File | Content |
| --- | --- |
| `measures.py` | The measures and where they are from |
| `shell.py` | Walls with windows and doors, the folding steps, roof, end wall, the tub between the bogies |
| `nose.py` | The front of the driving trailer |
| `interior.py` | Both decks, stairs, seats of both classes: what is seen through the windows. A rough desk until the cab is made |
| `ends.py` | Buffers, coupling, hoses, sockets, and the boxes behind the bogies |
| `bogie.py` | Bogie and wheelset, and what greases the first axle of the driving trailer |
| `textures.py` | Where everything is in `paint.png`, joints, shadows, the fine textures of the inside |
| `scene.py`, `shapes.py` | Materials and Blender objects; surfaces with holes, tubes, springs and so on |
| `cab.py`, `room.py`, `sheet.py`, `displays.py` | From the older driving trailer, not used yet |

## What differs from the older double-deck coaches

- The doors of the coaches are above the bogies, with folding steps below them. The wall goes down for them there.
- Eleven windows above and ten below on both sides. The ends of the two sides differ: a wide window and cupboards on the left, small
  windows with grilles on the right.
- The front: a lip around the opening for the coupling, lamps in the corners, a step up to the roof, the bent field around the side window.
- Trapezoid buffers at all ends, three brake discs on each axle.

The cross-section, the frame of the bogies and most window sizes are the same.

## What is measured and what is not

Lengths, height, width, pivots and doors are from data sheets; windows and the line of the front are from drawings and were checked in
photos. The front was measured in two photos whose cameras were calculated from known points.

Estimates: how the seats are spread, the rooms behind the entrances, the stairs, how deep the parts of the bogie are, and everything under
the floor of the tub.
