# Freight wagons: how the models are made

These scripts for Blender 5.1 make all freight wagons. What every wagon has (bogies, buffers, coupling, brake, writing, baking) is here once;
each wagon is a folder with one `wagon.py`, or a few more files beside it.

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- <wagon> <model> /tmp/out
blender --background --factory-startup --python-exit-code 1 --python liveries.py -- <wagon> ../../vehicles [livery]
blender --background /tmp/out/<model>.blend --python look.py -- /tmp/out paint=<paint.png> side quarter bogie
```

With `quick` at the end a build takes two seconds, but has no baked textures and writes only the `.blend` file. A full one takes about two minutes.

| File | Content |
| --- | --- |
| `bogie.py` | The bogie Y25 and its wheelsets, the same for all wagons, with sources |
| `ends.py` | Buffers, screw coupling, hoses, steps, handles, hooks for ropes, holders for the tail lamp |
| `brakes.py` | Reservoirs, cylinder, valve, pipe, levers, wheel of the parking brake |
| `writing.py` | Number with its check digit, table of loads, masses, lengths, warnings, plates for dangerous goods |
| `textures.py` | `Layout`: where faces lie in `paint`. `Relief`: joints, welds and ribs as a normal map. Noise and baking |
| `build.py`, `liveries.py`, `look.py` | Build a model, paint its liveries, take pictures |
| `scene.py`, `shapes.py`, `sheet.py` | Materials and Blender objects, shapes, drawing of texts; taken over from the class 218 |

## What a wagon.py has

| Name | Meaning |
| --- | --- |
| `LENGTH`, `PIVOTS` | Metres over the buffers and between the bogies, as in `physics.json` |
| `LAYOUT` | A `Layout` with the regions of `paint`. Sides should have at least 200 pixels for a metre |
| `MODELS` | Name of a model -> function that adds the faces of the wagon without bogies to a `Mesh`. A wagon that looks different when it is loaded has two |
| `relief()` | The `Relief` for the normal map of `paint` |
| `load()` | Only with the material `load` (coal, ore): colour, roughness and normal map of a picture that repeats |
| `LIVERIES` | id -> function that gives back a finished `Paint` |
| `VEHICLES` | The folders in `vehicles/` that get these liveries, or a dictionary: id of a livery -> its folders |

Front is -Y, the left side +X, Z = 0 the top of the rails. There are three materials: `paint` (liveries change it; every face needs the
name of its region), `underframe` (everything else, coloured by `tint`, whose fourth number says how much it is bare metal) and `load`.
More would cost a draw call for each wagon. What lies below 0.95 m over the bogies has to leave room for the wheels.

## Empty and loaded

A livery cannot change the mass, so a wagon is two vehicles: `tank-wagon` is loaded, `tank-wagon-empty` is not. Where both look the same they have
the same `model.glb`.

## Triangles

Trains have 30 of these. Drawn from close, bogies and wheelsets take 12 000 triangles, ends 1 600 each and the brake 900. A whole wagon should stay below 25 000.

## Numbers in physics.json

- Running resistance: `a` is 1.5 per mille of the weight (**estimate** for roller bearings); `c` follows the formula of Strahl, (0.007 + m) V² / 100
  in per mille with V in km/h, m = 0.04 for loaded and closed wagons, 0.05 for mixed ones and 0.1 for empty open ones. `b` is 0.
- Brake: where no source gives the braked weight it is an **estimate**: 65 % of the mass for 90 t and 100 km/h (S), 100 % up to 80 t and 120 km/h
  (SS). G and P have the same one, because they only differ in time; R does not exist and is the same as P.
- `rotatingMassFactor`: about 2.5 t for four wheelsets (**estimate**), so 1.03 loaded and 1.10 empty.

## Companies

All invented: WB Cargo (WBC), Railvanta (RVT), Tankoro (TKO) and Wagenkontor Nord (WKN). A web search on 2027-01-01 found no railway company with the last three
names; trademarks and the register of keepers were not checked.
