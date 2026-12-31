# Intercity coaches: how the models are made

These scripts for Blender 5.1 make both vehicles, `ic-coach` and `ic-driving-trailer`. They need nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- coach /tmp/coach
cp /tmp/coach/model.glb ../../vehicles/ic-coach/
blender --background --factory-startup --python-exit-code 1 --python build.py -- trailer /tmp/trailer
cp /tmp/trailer/model.glb ../../vehicles/ic-driving-trailer/
python3 displays.py ../../vehicles/ic-driving-trailer/cab.json
```

With `quick` at the end a build takes a few seconds, but has no textures and writes only the `.blend` file.

| File | Content | Used by |
| --- | --- | --- |
| `measures.py` | The measures and where they are from | both |
| `body.py` | Walls, windows, doors, roof, ends with the gangway | both |
| `nose.py` | The front of the driving trailer, from the windscreen to the seam behind the cab | trailer |
| `bogie.py` | Wheelset, the bogie with coil springs (MD 523) and the one with air springs (SIG 725) | both |
| `under.py` | Buffers, coupling, hoses, what hangs under the floor | both |
| `interior.py` | Seats, tables, racks, walls, toilet | both |
| `cab.py` | The cab: desk with instruments and levers, lining, glass door, seats | trailer |
| `cabkit.py` | What a cab is built from: switches, levers, gauges, displays, cushions | trailer |
| `sheet.py`, `fine.py` | The picture of the black panels with their signs; carpet, cloth and other fine textures | trailer |
| `displays.py` | Writes `cab.json`: what the levers do, what the instruments and displays show, with the German texts | trailer |
| `liveries.py` | Paints the liveries | both |
| `coach.py` | Puts the two vehicles together | both |
| `textures.py` | Where everything is in `paint.png`, shadows, joints | both |
| `scene.py` | Materials and Blender objects | both |
| `shapes.py` | Surfaces with holes, tubes, springs and so on | both |

## Which vehicles

- **Open coach: Bpmz 294.4**, the most common open coach of the second class in these trains, with 80 seats around tables and in rows.
- **Driving trailer: Bpmbdzf 296.1**, the only type with a cab in these trains, with a room for bicycles behind it.

Both are 26.4 m long, 2.825 m wide and 4.05 m high, with 19 m between the bogies. The masses and brake weights in `physics.json` are theirs.

## Measured and estimated

Length, width, height, bogies and mass are data of the real vehicles. The places of doors, windows and seats come from photos and seating plans, so they are right to a few centimetres. Estimates are: everything under the floor, the covers on the roof, the depth of the seats and racks, the inside of the bogies.

The doors do not open.

## The signs for the destination

Each side has one sign with orange lights, `sign_side`, in the middle of the black glass in its white frame. `signs` in `vehicle.json` says what is on it: the line, the destination, and the next station if it is another one.

The kind of the sign, its colour and the size of the lit field are from one small photo of a real one ([5] in `measures.py`). The number of lights (128 x 71) and the size of the letters are estimates. In the photo the number of the coach is at the right; it is left out, because the game has no such number. No photo shows a sign at the front of the driving trailer, so there is none. The empty frame between the windows is for a board and stays empty.

## The cab

It follows two photos through its glass door (see `measures.py`). The place of the camera was calculated from the windscreen, so the instruments and levers stand right to about 5 cm. The photos do not show everything clearly, so these are estimates: what most of the small switches are for, the scales of the small gauges, the seats, and the wall behind the driver.

Two levers share `cab.combined_lever`: the one next to the direction pulls, the one at the right is the electric brake of the locomotive. The needles for the battery and the main reservoir rest at zero, because the simulation has neither. Lamps and switches of systems that do not exist yet (PZB, LZB, Sifa, doors, horn, lights) move, but do nothing; their names say so in the game.

## Weight

A train has ten of these, so they are kept light. All seats of a coach are one object together with the room, and shapes that repeat (bogies, wheelsets) are in the file once.

## Painting them

`paint-layout.png` shows what of the texture is used by which vehicle.

`paint` is the only texture that a livery replaces, 4096 x 4096 pixels with the same layout for both vehicles. Each side is cut in the middle of the coach into two rows, 255 pixels for a metre.

| Row | Starts at pixel | In it |
| --- | --- | --- |
| 1 | 8 | Left side, front half, front on the left |
| 2 | 766 | Left side, rear half |
| 3 | 1524 | Right side, rear half, rear on the left |
| 4 | 2282 | Right side, front half, front on the right |
| 5 | 3046 | Front (middle line at column 480) and rear (at 1400), 280 pixels for a metre |

The roof is in two columns at the right, the front half (middle line 3566) and the rear half (3916), with the front at the top. The square at column 2000 in row 5 is the cloth on the headrests of all seats.

Paint everything clean: the game adds the dirt, as much as `wear` in the `livery.json` says.

`liveries.py` paints the three liveries for both vehicles, each with one function. A new one is a new function there, and a folder with a `livery.json` in both vehicles:

```bash
blender --background --factory-startup --python-exit-code 1 --python liveries.py -- ../../vehicles [id]
```

| Livery | After |
| --- | --- |
| `wb-intercity` | The light grey Intercity coaches with the red stripe |
| `flexi-train` | The completely green coaches that a German open-access railway had at first, with the slanting stripes of the class 193 in this repository |
| `flexi-train-stripe` | Invented: the first one with a green stripe |

No photo shows a driving trailer in one of the green liveries, so those two are invented. The railways are invented too, with their names, signs and numbers. No logo and no lettering is copied. The number ends with the check digit of the UIC, and the weights beside it are those in `physics.json`. The writing is in Inter, which comes with Blender (SIL Open Font License), and FLEXI-TRAIN in the font built into Blender.
