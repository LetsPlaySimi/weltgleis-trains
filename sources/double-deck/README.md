# Double-deck coaches: how the models are made

Two vehicles from one set of scripts: the coach (`double-deck-coach`) and the driving trailer (`double-deck-driving-trailer`). They share
windows, doors, seats, roof, bogies and the rear end. The scripts need Blender 5.1 and nothing else.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- coach /tmp/coach
cp /tmp/coach/model.glb ../../vehicles/double-deck-coach/
blender --background --factory-startup --python-exit-code 1 --python build.py -- trailer /tmp/trailer
cp /tmp/trailer/model.glb ../../vehicles/double-deck-driving-trailer/
```

Each takes about three minutes; with `quick` at the end a few seconds, but without baked shadows. The folder then also has a `.blend` to look
at, and `place.npz`, which says where on the coach every point of the paint is.

| File | Content |
| --- | --- |
| `measures.py` | The measures and where they are from |
| `shell.py` | Walls with windows and doors, roof, end wall with the way to the next coach, the tub between the bogies |
| `nose.py` | The front of the driving trailer |
| `interior.py` | Both decks, stairs, seats, lamps: what is seen through the windows |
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
