# Double-deck coaches: how the models are made

Two vehicles from one set of scripts: the coach (`double-deck-coach`) and the driving trailer (`double-deck-driving-trailer`). They share
windows, doors, seats, roof, bogies and the rear end. The scripts need Blender 5.1 and nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- coach /tmp/coach
cp /tmp/coach/model.glb ../../vehicles/double-deck-coach/
blender --background --factory-startup --python-exit-code 1 --python build.py -- trailer /tmp/trailer
cp /tmp/trailer/model.glb ../../vehicles/double-deck-driving-trailer/
python3 displays.py ../../vehicles/double-deck-driving-trailer/cab.json
```

Each takes about three minutes; with `quick` at the end a few seconds, but without baked shadows. The folder then also has a `.blend` to look
at, and `place.npz`, which says where on the coach every point of the paint is.

| File | Content |
| --- | --- |
| `measures.py` | The measures and where they are from |
| `shell.py` | Walls with windows and doors, roof, end wall with the way to the next coach, the tub between the bogies |
| `nose.py` | The front of the driving trailer |
| `interior.py` | Both decks, stairs, seats, lamps: what is seen through the windows |
| `cab.py` | The driver's desk with its displays, levers and switches |
| `room.py` | The room around it: lining, blind, ceiling, the wall behind with door and fuses, the seat |
| `sheet.py` | Draws the panels of the cab with their signs |
| `displays.py` | Writes `cab.json`: what the controls do and what the displays show, with the German texts |
| `ends.py` | Buffers, coupling, hoses, sockets, steps, boxes and air tanks beside the bogies |
| `bogie.py` | Bogie and wheelset |
| `textures.py` | Where everything is in `paint.png`, joints, shadows, the fine textures of the inside |
| `scene.py` | Materials and Blender objects |
| `shapes.py` | Surfaces with holes, tubes, springs and so on, as for the class 193 |

## Version

The low-entry coaches that Bombardier built in Görlitz from 2004 on, DBpza 780 and DBpbzfa 766, with doors between the bogies and the
round front. Railways of the state and private ones ran both.

## What is measured and what is not

Lengths, height, width, pivots and doors are from data sheets, the windows from a drawing, checked in photos. The front was measured in a
photo whose camera was calculated from known points. The bogie is measured in a photo exactly from the side.

Estimates: how the seats are spread over the decks, the stairs, how deep the parts of the bogie are, the roof between the air conditioning,
and everything under the floor of the tub.


## The cab

One photo shows the desk of a DBpbzfa 766, and two show that of the class 146.2, which has nearly the same. The known size of the displays
gave the camera of each photo and with it the places of everything on the desk; both agree to about 2 cm. How far the desk stands behind the
windscreen, and how high, follows from the edge of the windscreen in the same photo. The sources are named in `cab.py`. The pieces that it is
made of (switches, displays, seat) are those of the classes 193 and 245.

Estimates:

- the panel for train protection, current collector and main switch at the left end, which is outside the photo; it follows the class 146.2
- the wall behind the driver, the ceiling, the seat, everything below the desk, and the height of the floor
- what the small lever at the right, the white switch and the button in the white ring do
- the pages of the displays: those of this trailer are off in the photo

The real pressure gauge has a second, red needle for the main reservoir. The simulation does not have that pressure, so it is left out.
Traction and electric brake have a lever each, but one value in the game: whoever moves one takes the other back to 0.
