# Making a vehicle: what the class 193 taught us

This is for whoever makes the next locomotive or coach. The class 193 Vectron was the first vehicle with a real model. It was made in one
day (2026-12-30) with scripts for Blender, from the first photo to the published archive, with a working cab and five liveries. Everything
here was done and seen while making it. What was not is marked as a **guess**.

Read these first, they are not repeated here:

- [train-format.md](https://github.com/LetsPlaySimi/weltgleis/blob/main/docs/train-format.md): files, names, axes, limits, `wear`
- [cab-format.md](https://github.com/LetsPlaySimi/weltgleis/blob/main/docs/cab-format.md): levers, buttons, screens
- [sources/class-193/README.md](../sources/class-193/README.md): what each script of the class 193 does
- [CONTRIBUTING.md](../CONTRIBUTING.md): rules and limits

Contents: [Order of work](#1-order-of-work) · [References](#2-reference-pictures) · [Blender](#3-blender) · [How the model is
built](#4-how-the-model-is-built) · [Looks](#5-what-makes-it-look-good) · [Liveries](#6-liveries) · [Checking](#7-checking) ·
[Mistakes](#8-mistakes-and-how-to-avoid-them) · [Tools](#9-tools-to-copy)

## The ten things that matter most

1. **Look at photos of the same spot before you build it, and beside your picture afterwards.** Gratings, lamps, buffers, pedal and side
   panel were criticised, and photos of all of them were already on the disk.
2. **Real surfaces from the start.** Flat colours with one roughness look like a plastic model, however good the shape is.
3. **Small things are real geometry:** teeth of gratings, lenses, bolts, springs, hoses, handles. They catch the light.
4. **Search the cab for what a driver uses, not only the desk:** pedals, panels beside both doors, door handles, the wall behind.
5. **Paint clean.** The game adds dirt, and differently each time.
6. **No real names, signs or logos**, also not on a lamp or a buffer.
7. **Look at it in the game**, not only in Blender. Shadows, glass, flicker and brightness are different there.
8. **Never test in the game data of the maintainer**, and never change what is open in their Blender without asking.
9. **One full build at a time on this computer.** It takes 6.4 GB of memory at its peak.
10. **`main` of this repository publishes to all players.** Merge only when the maintainer has seen the pictures and said yes.

## 1. Order of work

The maintainer wants the work in phases, sees pictures at the end of each, and gives the go for the next one.

| Phase | Steps | Took |
| --- | --- | --- |
| 1 Exterior | Read the formats · fetch references · choose one version of the vehicle and say why · measures with sources into `measures.py` · body, bogies, ends, roof · unwrap and bake · compare with photos · `check-trains` · drive it in the game · **show pictures** | 1 h 15 min, then 20 min for two rounds of corrections |
| 2 Cab | Ask what the simulation lacks and which language the screens have · photos of the cab · desk, panels, levers, screens, `cab.json` · click through it in the game · **show pictures** | 1 h 15 min, then 1 h for the corrections |
| 3 Liveries | Photos of real ones for the division of colours · invent names and check them · paint · in the game · **show pictures** | 20 min for four, 5 min for another one |
| 4 Publish | After a clear yes: pull request, check, merge, look at the release and at the page "Vehicles" in the game | 15 min |

These times are of an agent that works without a break; the full builds of 6 to 7 minutes are in them.

Show at each stop: your picture **beside a photo from the same angle**, pictures from the game, the number of triangles and megabytes, and
an honest list of what differs from the real vehicle and what is an estimate. Everything in the repositories is in English.

### What the maintainer criticised, and what to do from the start

| Said | Reason | Do this |
| --- | --- | --- |
| "There is some kind of grid above the buffers" (with two photos) | There was only a smooth dark plate | Steps and plates above the buffers are gratings: raised holes with teeth, serrated edges, smooth strips with screws. `grating()` in `ends.py` |
| Lamps and buffers should be like the photo | Plain reflectors, evenly grey buffers | Single lenses and rings of LEDs in a housing behind glass; rubbed steel with a dirty edge on the buffers |
| "All the details tremble", also the screen | The game calculated far from its origin; every part was rounded by itself to 1 mm | Solved in the game (`WorldOrigin.cs`): it was 2 pixels, now 0.1. If something trembles again, it is a bug of the game, not of your model |
| The Sifa pedal is missing | The photos of the foot well were not studied | Foot well: plate with raised drops, pedal, second switch beside it, foot switch at the doors |
| The panel beside the door is only on one side and looks bad | Made only roughly, although there was a photo of it | Same panel at **both** doors, after a photo: driving while leaning out of the window has to work |
| The door handle looks bad | A placeholder | Handle of metal with plate and lock, hinges, rubber seal, grab rails |
| Behind the driver there should be a door to the machine room and a panel for brakes and safety systems | The rear wall was empty | Fuses, parking brake, battery, the switches that cut out LZB, PZB and Sifa. Model all six sides of the room |
| First the key, turn it, then choose a direction | The cab was ready to drive | `cab.key` exists in the game. A cab with a lock starts parked with the key out |
| "It looks like a plastic model, not like a real locomotive. There is no real texture, only a flat matt surface" | One colour and one roughness for each part | Fine repeating textures with normal, roughness and metal maps, baked shadows, see [5](#5-what-makes-it-look-good) |
| The previews in the list of downloads are wrong | The pictures were not uploaded by the publishing action | Fixed. After publishing look at the page "Vehicles" in the game |

What they liked: the finished liveries ("this looks very good so far"). What they asked for afterwards: dirt that differs from vehicle to
vehicle. That is in the game now and works for every new vehicle.

Decisions of the maintainer that will hold for the next vehicles too, unless they say otherwise:

- The exterior first, then the cab, then liveries.
- What the simulation does not have (train protection, main switch, pantographs, lights, horn, doors) has its switches and its empty
  fields. **Do not fake values.**
- Screens are in English, and a livery can choose another language with `"language": "de"`.

## 2. Reference pictures

They stay **outside every repository**, in `~/code/weltgleis-references/<class>/`, with a line for each in `SOURCES.md` there (address and
licence). They are only for looking: never a texture, never committed. Do not download or copy 3D models of other people, and do not trace
those of other games.

### Where the good ones were

1. **Wikimedia Commons, by category.** By far the best source: 126 photos of the outside, 24 of the cab, 11 of liveries. There are
   categories for single parts of a class: "Siemens Vectron bogie", "… front view", "… MS roof", "… driving cab", "… interiors". Start
   with the category of the class, list its subcategories, and look into each. Best of all were photos by people who document vehicles:
   straight from the front, close to the bogie, from bridges onto the roof.
2. **Trade fairs** (InnoTrans, Trako, Czech Raildays): clean vehicles, from all sides, with open cabs. The names of the fairs are in the
   file names.
3. **Data sheets of the maker** (Siemens: `assets.new.siemens.com`) and of leasing companies (Akiem): length, width, height, pivots,
   wheels. The maker's sheet of the bogie had a drawing of it.
4. **Rescue sheets for fire brigades** on `deutschebahn.com` (the class 193 is in "TP BEV X4E 193"): a side view and a top view to scale.
   This gave nearly all heights and lengths of the side. Look for one of your vehicle.
5. **Guides for other simulators**, only to learn which switches exist and what they are called. A numbered list of controls with a
   picture told us what is on the panel behind the driver. Its measures and the rest of that wall are estimates.

Categories that exist for the next vehicles (looked up on 2026-12-31, their pictures not viewed): "DBAG Class 101" (500 files or more)
with "DBAG Class 101 locomotive parts" and **"Train interiors of DBAG Class 101"**; "DB Class 245" (about 60 files) and "Bombardier TRAXX
P160 DE ME"; "Bpmmz 284" (only 2 files). For the double-deck coaches the guessed names of categories were empty and the search was too
busy: begin at a photo in the Wikipedia article of the class and go up to its categories.

### What did not work

- **The text search of Commons** often answers "Search is currently too busy", and finds little with German words. Categories always
  worked.
- **Asking Commons quickly:** error 429 after a few requests, then a pause of 10 minutes. Wait 2 s between questions and **12 s between
  pictures**, and obey `Retry-After`. 100 pictures take about 20 minutes, so let it run in the background while you read and measure.
  Several sessions at once share one address: **guess**, that they then share the limit too. Do not all download at the same time.
- **Web searches for a photo of the wall behind the driver**: two searches, none found. After a few minutes build a plausible one and
  **say that it is an estimate**.
- **Forum attachments** were found but not used. Photo sites other than Commons were not tried.

### How many, and which views

Roughly 20 pictures did the work; the others settled single questions. Collect these before you model:

| Needed | For |
| --- | --- |
| Straight from the front, camera at half the height | Outline, windscreens, lamps. The most important picture |
| From the front, low and close | Buffers, coupling, hoses, plough |
| Side, square to it, from far away with a long lens | Lengths, doors, windows, frame |
| Each bogie, square to it, close | Everything between the wheels |
| Roof from a bridge, from both ends, and the top view of a drawing | Order of the equipment |
| Quarter view in sunlight | How the surfaces are bent |
| Buffer, lamp, handle, step, grating, each close up | The things that make it real |
| Cab: from the driver's seat, whole desk with the screens on, each panel, foot well, both doors, ceiling, rear wall | The cab |
| Two or three of each livery to imitate, from both sides | Division of the colours |

For coaches add **(guess)**: both end walls with the gangway, door areas, a look through the windows at seats and luggage racks, and for
driving trailers the cab like that of a locomotive.

Make a contact sheet first, then look only at the best ones at 1300 to 1900 pixels:

```bash
nix run nixpkgs#imagemagick -- montage ~/code/weltgleis-references/<class>/commons/*bogie* -label '%f' -tile 5x -geometry 480x400+3+3 sheet.jpg
```

### Measures from drawings and photos

- Take a side view, crop it, and enlarge it to 1900 pixels. One known length gives the scale: 18.98 m over buffers, then every edge is
  `pixels / scale`.
- **Check the scale upwards by itself.** The drawing of the class 193 was squeezed in height. The axles, the buffers (about 1.05 m) and
  the known total height gave the second scale.
- Photos are good to a few centimetres if they are taken square to the side from far away. Use something close to the place you measure,
  such as the wheels or the distance between the axles, not the length of the whole vehicle.
- Sizes in the cab come from the screens: 10.4 inches is a standard size.
- Write every number into `measures.py` with `[1]`, `[2]`, `[3]` for its source. Numbers without one are estimates. If `physics.json` has
  an estimate that a data sheet knows better, correct it there and name the source.
- `length` and `bogieSpacing` in `physics.json` have to match the model.

### Comparing

Set up cameras in Blender that take the same picture as a photo: same height, same side, a long lens for far photos (76 mm at 10 m from
the front, 29 mm from close), and the same size. Move the camera until windscreen and buffers are at the same places, then put both beside
each other:

```bash
nix run nixpkgs#imagemagick -- montage photo.jpg render.png -tile 2x -geometry 950x+4+4 compare.jpg
```

Go through it from top to bottom and write down every difference before you correct the first one. Do this for front, side, bogie, roof,
buffers, and later for each panel of the cab. The first round found wheel rims that were too bright and a gap in the ceiling of the cab.

**Better than moving the camera by hand (Intercity 2 coaches): calculate it.** Eight to twelve points of the vehicle whose places are known
from the drawing (axles, door corners, window corners, joints) and their pixels in the photo give position, direction and focal length by
least squares. Then:

- `look.py` takes the picture from exactly there, so photo and model can be compared pixel by pixel, also at an angle.
- The other way round, a pixel gives a ray, and where it meets a known plane is a measure. The line of the front came from there.
- One wrong point spoils it: print the error of each point, and look at those above 3 or 4 pixels. In the first try a corner was given
  the wrong height, and the front came out 0.2 m too far back.
- **Look through the windows of the vehicle.** No photo of the cab of the Intercity 2 trailer was found, but a photo from the front in full
  size (5600 pixels; Commons shows a small one first) had it behind the windscreen, once it was made much brighter. With the calculated
  camera even the wall behind the driver could be measured. Render the same view and compare: here door, window and panel fit to a few centimetres.
- Small drawings of rescue sheets are worth enlarging ten times without smoothing. Lines of one pixel are still good to about 3 cm.

### A vehicle that looks like one you already have

The Intercity 2 coaches grew out of the older double-deck coaches. The cross-section, most window sizes and the frame of the bogies are the
same; doors, front, buffers, end walls, grilles and roof are not. Copy the scripts, but go through a list of all parts with a photo of the
new vehicle beside each, and mark it "same" only after you have seen it. **Compare both sides**: their windows and grilles differ.

## 3. Blender

### Scripts without a window are the right way

The whole vehicle is made by scripts that run in Blender 5.1.1 without a window:

```bash
blender --background --factory-startup --python-exit-code 1 --python build.py -- <folder> quick
```

- The result is the same every time, a change is a change of a line, and the sources in the repository are small text files.
- `--factory-startup` keeps the settings and add-ons of the maintainer out. `--python-exit-code 1` makes errors visible.
- There is no Python on this computer outside of Blender. Blender's has NumPy.
- Pictures for yourself: **EEVEE** in the background, a few seconds each, see [look.py](#lookpy). Cycles had no graphics card here (only
  the processor, 20 to 40 s for a picture). It is only needed for baking.
- If EEVEE does not find the graphics card, put `LD_LIBRARY_PATH=/run/opengl-driver/lib` before the command. The last run did not need it.

### The MCP server

It drives the **one window that the maintainer has open**. For the class 193 it was used for one thing only: showing them the finished
model (through the port described below, because the tools came later). The tools were tried once more for this guide, reading only:

| Tool | What it does | Tried |
| --- | --- | --- |
| `get_blendfile_summary_path_info` | Which file is open, and `is_dirty`: are there unsaved changes | yes |
| `execute_blender_code` | Runs Python in the open window; give back data by setting `result = {…}` | yes |
| `get_screenshot_of_area_as_image` (`VIEW_3D`) | What the maintainer sees | yes |
| `execute_blender_code_for_cli` | Opens a `.blend` in a **separate** Blender without a window. Does not touch the open one, and only changes the file if your code saves it | yes |
| `render_viewport_to_path` | Renders with the settings of the open scene | no |

Use it to look at something together with the maintainer, or to read what they made. Do not build a vehicle with it: what is made in the
window is not repeatable, and a long operation blocks their Blender (**guess**).

If the tools are not in your session, the add-on can still be reached at `127.0.0.1:9876`: send this
as JSON with a zero byte at its end, and read until the next zero byte:

```json
{"type": "execute", "code": "result = {}", "strict_json": false}
```

**Before anything that changes the window**, ask `get_blendfile_summary_path_info`:

- `is_dirty` is true or it is a file that you do not know: **do not touch it.** Ask the maintainer. Opening another file throws unsaved
  work away.
- Only an untouched start scene, or your own file without changes: you may open your model there, but say so.

**Several sessions and one window:** there is only one Blender with one open file, one selection and one mode, and every session talks to
the same one. Whoever opens a file takes it away from all others, and from the maintainer. We did not try two at once, and nothing in the
tools reserves the window for anybody. So: **nobody works in the window.** Everybody builds without a window, into a folder of their own;
that works side by side as far as the memory reaches ([7](#7-checking)). To show something, send pictures, or ask the maintainer to open
your `.blend`.

### Traps

- **Bevels and rounded corners** cost triangles fast. Bevels below 6 mm are skipped by `Mesh.box`.
- **Faces turned inside out** look fine in Cycles and are dark or missing in EEVEE and in the game. Test it: the normal from the order of
  the corners has to point the same way as the one you give. This found several.
- **"Mesh … is not valid, and may be exported wrongly"** from the exporter: the same face twice. `scene.make` drops them.
- **Occlusion** reaches the glTF only through a node group called exactly `glTF Material Output` with an input `Occlusion` (see
  `textures.connect`).
- The exporter warns "More than one shader node tex image used for a texture" when a texture is mixed. The file was right anyway.
- **Names:** `lever_power.001` is ignored by the game. That is right for the copy of the cab at the rear, and wrong for everything else.
- **Python writes `__pycache__`** into the sources; it is in `.gitignore`.
- **A dictionary with the same key twice** keeps only the last one, without a warning, see [8](#8-mistakes-and-how-to-avoid-them).

## 4. How the model is built

### Scripts, and what can be used again

No booleans and no modifiers: a class `Mesh` collects faces with a normal for every corner, and curved surfaces are functions with holes
cut into their flat outline. That gives clean shading with few triangles.

| Script | For another vehicle |
| --- | --- |
| `shapes.py` | **As it is.** Boxes, prisms with holes, lathes, tubes, cables, springs, curved surfaces, triangulation. Knows nothing of a vehicle |
| `scene.py` | As it is, with your own `MATERIALS` and `TILED` |
| `sheet.py` | As it is: draws panels, signs and texts into a picture, with roughness and height |
| `textures.py` | Mostly: noise, `bake`, `glow`, `connect`, the fine textures (`moulded`, `flakes`, `speckled`, `drops`, `ribs`, `holes`). **New:** `place()` and `seams()`, which are the layout and the joints of the class 193 |
| `build.py` | The order of steps, unwrapping and baking stay. The list of objects is yours |
| `cab.py` | Classes `Frame` and `Kit`, and `button`, `toggle`, `lever`, `display`, `screen`, the signs. The layout of the desk is that of the class 193 |
| `room.py` | Seat, screws, grab rails, fire extinguisher, door with handle, panels as patterns. Measures are not |
| `displays.py` | The drawing functions, the dial and the ring of force. The pages of the screens are those of the class 193 |
| `ends.py` | `bolt`, `grating`, hoses, buffers as a pattern |
| `bogie.py`, `roof.py`, `body.py` | Patterns to read. `insulator`, `pantograph`, `bar` in `roof.py` are useful for the class 101 |
| `liveries.py` | `Paint.fill`, writing, `check_digit`. The places on the vehicle are new |

**Copy what you need into your own `sources/<id>/`** and do not import from the folder of another vehicle: all of them have modules with
the same names, such as `measures`, and the class 193 would change with yours. A common library would be better in the long run, but not
while several people start at the same time. Propose it to the maintainer afterwards.

One end is built (y < 0) and turned round for the other (`TURN`); what is the same left and right is built once and mirrored (`MIRROR_X`).
The desk is not symmetric, so the cab is never mirrored. Front is -Y, and **+X is the left side** of the vehicle.

### Objects

```
body, equipment, fittings, glass          the body: paint / dark parts with the baked texture / small materials / transparent
bogie_front, bogie_rear                   empties, 9.5 m apart, the rear one turned by 180 degrees
  frame_…, cables_…                       share their meshes
  axle_front_1, axle_front_2, …           share one mesh, origin in the middle of the axle
cab_front, cab_rear                       empties, the rear one turned by 180 degrees
  cab_room, cab_fixed                     what does not move
  lever_…, button_…, switch_…             each with its origin at the pivot
  driver_eye                              empty
```

- **Glass is an object of its own.** The game lets a mesh cast no shadow only if all of its materials are transparent. Otherwise no sun
  comes into the cab.
- Pantographs belong to the body. One is up, with its top at 5.5 m.
- Buffers have to lie at the length in `physics.json`, 1.75 m apart and 1.06 m high, or the game puts the grease beside them.
- Normals point outwards, or the game does not find the walls for its dirt.

### Budget

At most 150 000 triangles, counted once for shared meshes, 40 MB, textures of 4096 pixels. The class 193:

| Part | Triangles |
| --- | --- |
| Body: equipment on the roof, below the floor and at the ends | 43 200 |
| Body: small materials (handrails, hoses, lamps, gratings) | 27 500 |
| Body: painted skin and glass | 6 600 |
| One cab (the second one shares it) | 49 100 |
| One bogie frame with cables (shared) | 17 200 |
| One wheelset (shared) | 2 700 |
| **In the file** | **147 000** |
| Drawn by the game close up | 221 000 |

The file has 21.5 MB, of these about 15 MB textures. The painted skin is the smallest part: the detail is in what hangs on it. Gratings
alone take 11 000.

**A coach has to be much lighter**, because there may be ten in a train. The format says 20 000 to 60 000 triangles are enough. **Guess**
for a coach: 10 000 for the bogie, 15 000 for the body with doors and ends, 15 000 for the interior seen through the windows. Seats should
share one mesh. For a family (coach and driving trailer) make bogies, windows, doors and the interior once and use them in both.

**Levels of detail** are made by the game when it loads the model (`GenerateLods`); do not make any. It also compresses the textures.

### Texture layout

- **`paint`**, 4096 × 4096, is laid out by hand, because people paint on it: both sides upright, so that writing is not mirrored, then the
  roof, then the two ends. 221 pixels for a metre at the sides, 620 at the ends. The place comes from a formula (`place()`), not from
  unwrapping. A picture of the layout is in `sources/class-193/paint-layout.png`. Check that nothing overlaps: count for every pixel how
  many triangles cover it. It was 0.25 % at first (edges of sheets), then 0.001 %.
- For a coach of 26.4 m 4096 pixels give about 150 pixels for a metre along the side. **Guess:** divide each side into two halves in rows
  below each other if that is too coarse for writing.
- **`underframe`**, one 4096 atlas for all dark parts, unwrapped by `smart_project` and packed with `CONCAVE`: 58 % used, about 214 pixels
  for a metre. Large hidden faces, such as the floor from below, eat it up: leave them out or scale them down.
- **Cab panels:** one drawn picture of 4096 × 2048 with 1650 pixels for a metre. Small parts in plain colours use swatches in the same
  picture, so they need no materials of their own.
- **Cab surfaces:** textures that repeat, in the first UV map in metres, and baked shadows of the room in the second one, `shade`.

### Baking

- Shadows (AO) with Cycles on the processor, 24 to 96 samples. Colour, metal, place and normal of every point are baked as light (`glow`)
  with one sample, and NumPy makes the picture from these: noise that follows the place in space has no seams.
- Bake the wheels without their surroundings, since they turn.
- Hide what is transparent while baking, and hide the buttons when you bake the panel below them, or their places turn
  black. Levers stay, because their shadows are wanted.
- In the cab bake twice: a distance of 0.4 m for corners, and 30 m for how much sky comes in.

### The cab

- Panels are flat places (`Frame`) with metres to the right and up. Signs are drawn in the same metres, so a button always sits on its
  sign.
- Parts lying on each other: 3 mm apart. Screens 7.5 mm deeper than their frame, with a real hole in the frame. Lying flat on each other
  they flickered, and screens vanished.
- Parts that move use swatches, not the repeating textures.
- `cab.json` is written by a script too. 4 screens, their frames with keys, and all languages in one file.
- The key: `cab.key`. The direction can only be changed while standing; in tests put the parking brake on first, or the train rolls and
  the switch seems broken.
- Say in the README what is estimated.

## 5. What makes it look good

**Roughly in the order of how much it changed, in our judgement:**

1. **Shadows in the texture.** Baked occlusion in corners, below the frame and behind the handrails. Without it parts seem to float.
2. **Roughness that varies.** Never one number for a whole surface: noise in space, 0.30 to 0.45 for paint, more in dust, less on bare
   metal.
3. **Colours darker than you think.** In linear values black plastic is about 0.03, light lining 0.77 at most, grey paint 0.6, steel 0.25
   to 0.55.
4. **Real geometry for small parts**, with bevels only where light catches them.
5. **Metal is metallic 1** with a rough texture: chequer plate, handles, treads of the wheels. Grey plastic does not become metal by its
   colour. The rubbed buffers are an exception: a picture of light grey steel that is not metallic.
6. **Grain:** moulded plastic, speckled floor, ribbed cloth, sheet with holes; the normal map is weak, but it is there.
7. **Joints** between sheets as fine lines in the normal map of `paint`.
8. **Colour accents** that the real one has: red pantographs, brown and blue insulators, yellow and red taps on the hoses, blue edge of the desk.
9. **Signs and writing** at the right size: numbers, weights, arrows, warning triangles.

| Looked bad | Why | Now |
| --- | --- | --- |
| Cab like plastic | One flat colour for each part | Repeating textures with normal and roughness, baked shadows |
| Cab dark, stripes in the lamps | Glass cast shadows | Glass is an object of its own |
| Black panels grey and cloudy in the sun | Too smooth, too much grain | Roughness 0.70, less grain, occlusion 0.45 |
| Wheel rims shining | Clean steel | Brown grey dirt, only the tread is bright |
| Silver livery looked white in the sun | Colour too light | A darker grey |
| Mountains of a livery ugly | Even zigzag | Several ridges with light and shaded sides and snow |
| Dirt on the roof like camouflage | Large, high contrast noise | No painted dirt at all any more |
| Buffers grainy | Noise too fine and strong | Calmer steel, scratches along one direction |
| Cables with corners | Too few steps | `Mesh.cable` with a spline |
| Screens jagged from far away | Thin lines | Solved in the game (`screen.gdshader`) |
| Sky seen through the ceiling of the cab | Lining ended at the wall | Let lining, floor and ceiling go on behind the joint |

## 6. Liveries

- A livery is `livery.json` and `textures/paint.png`. All five are painted by `liveries.py`, one function each, after the layout of the
  texture. The background is drawn with fields: a colour wherever a formula is above 0, with an edge of one pixel. That gives waves,
  slanted stripes and mountains without a drawing program.
- **Only `paint` can be replaced.** Anything that a livery should colour has to have this material: front, frame, roof of the cabs.
- **Writing is upright on both sides**, so draw it twice and do not mirror it. A field at one end of the vehicle (Gleispool) is at the
  same end on both sides, that is mirrored in the picture.
- **Names and signs are invented**: WB, Flexi-Train, Vltavské dráhy (VD), Helvetische Bundesbahnen (HBB), Gleispool. The colours may
  remind of a real railway; name, logo and lettering may not be copied. Search the web for every new name in quotation marks, with
  "railway" in the language of the country. This does not check trademarks; tell the maintainer. Use WB and Flexi-Train again for vehicles
  that run with these trains, in the same colours: WB red `#c4161c`, Flexi-Train green `#6fce08` on the class 193.
- Leave out the names of makers, too, also where the real one has them in relief.
- Fonts: Inter comes with Blender (SIL Open Font License), and so does the one built in. Do not imitate the lettering of a railway.
- Numbers are invented, but the check digit is right (`check_digit`), and the weights are those in `physics.json`.
- **Paint clean.** Dust, streaks, grease and scratches come from the game. `wear` in `livery.json` says how much:

  | | `wear` |
  | --- | --- |
  | Freight locomotive (WB, class 193) | 0.3 to 1 |
  | Leased locomotive (Gleispool) | 0.2 to 0.8 |
  | Passenger, class 193 | 0.05 to 0.45 (VD), 0.1 to 0.5 (Flexi-Train), 0.2 to 0.7 (HBB) |
  | Passenger, class 101 (WB) | 0 to 0.5 |
  | Not said: locomotive, coach, wagon | 0.1 to 0.6, 0.1 to 0.5, 0.4 to 1 |

- As soon as there is a `model.glb`, **no `livery.json` may have a `paint` block** any more. A livery without a texture shows the plain
  grey of the model.
- `left.png` and `right.png` are made by the game and belong into the commit. Take them again after **every** change of the model or a
  texture. The left one is the preview in the list of downloads.

- **A line that bends over the vehicle can be measured.** For the red stripe of the Intercity 2 trailer a script walked over the surface of the
  model, calculated for each point the pixel in the photo (see the calculated camera in section 2), and noted where it was red. That gave
  the lower and upper edge every 20 cm, around the corner to the front as well. Drawing it by eye would have taken several rounds.
- **A line that crosses from one piece of the texture to the next shows every error of the layout.** The stripe had a step of 1.7 cm at the
  edge of the front: the walls had been calculated 4 pixels too low, which nobody saw as long as the vehicle was grey. Test it early: take
  points on the shared edge, and compare the place that each of the two pieces has for them.
- **A white vehicle needs its dark lines.** Frames of windows, joints of doors and slats that looked right on grey were too thin and too pale on
  white. Compare these again with the photos once the livery is on.
- **Fine slats belong into the texture.** Thirty modelled slats looked right from near, and white or patterned from 50 m, because each is then
  thinner than a pixel. In the texture they turn into an even grey, as on the photos, and cost no triangles. `liveries.py` has to draw them, too.

## 7. Checking

Work in **your own worktrees** of both repositories. The camera tour below changes files in `game/scripts` for a moment; two sessions in
one worktree would disturb each other.

Once for a new worktree of weltgleis:

```bash
nix develop -c dotnet build game/Weltgleis.csproj
```

```bash
nix develop -c godot-mono --headless --path game --import
```

Once for your test data. The game reads everything below `XDG_DATA_HOME`, so the data of the maintainer are safe:

```bash
export XDG_DATA_HOME=/tmp/my-test-data
mkdir -p $XDG_DATA_HOME/godot/app_userdata/Weltgleis/{routes,trains}
cp -r ~/.local/share/godot/app_userdata/Weltgleis/routes/<route>* $XDG_DATA_HOME/godot/app_userdata/Weltgleis/routes/
echo '[{"vehicle":"class-193","livery":"wb-traffic-red","turned":false},{"vehicle":"ic-coach","livery":"wb-intercity","turned":false}]' > $XDG_DATA_HOME/godot/app_userdata/Weltgleis/trains/train.json
```

The commands, with `<vehicles>` for the folder `vehicles` in your worktree of this repository:

| What | Command | Time | Memory |
| --- | --- | --- | --- |
| Quick build, no baked textures | `blender --background --factory-startup --python-exit-code 1 --python build.py -- <out> quick` | 40 s | 1.4 GB |
| Full build | the same without `quick` | 6 to 7 min alone, 8 min 20 s beside a running game | **6.4 GB** |
| Pictures in Blender | `blender --background <out>/class-193.blend --python look.py -- <folder> front side` | 15 s, then 1 to 2 s for each picture | 1.7 GB |
| Liveries | `blender --background --factory-startup --python-exit-code 1 --python liveries.py -- <vehicles>/class-193/liveries [id]` | 6 s for one | 1.1 GB |
| Check | `nix develop -c dotnet run --project tools/Weltgleis.Packs -- check-trains <vehicles>` | 5 s | |
| Side pictures | `nix develop -c godot-mono --path game -- --vehicles <vehicles> --take-pictures` | 55 s for five liveries | |
| Tour through the game with pictures | `bash tour.sh <vehicles> <route> <folder>` | 45 s | 3.2 GB, 1330 MB on the card |

Measured on 2026-12-31 on this computer: 12 threads, 15 GB of memory, a graphics card with 6 GB. Two things matter with several sessions:

- **Full builds one after another.** Look at `free -m` first and start one only if about 7 GB are "available". With 6 GB it went through,
  but pushed other programs into the swap. Two at once do not fit. Baking uses all threads: two at once would gain nothing
  (**guess**). Use `quick` for shapes and bake only when these are right.
- **One game at a time** with the tour. The desktop and the open programs already take 2.6 to 2.8 GB of the card. Frame rates measured
  beside another build or game mean nothing.

There is no lock between the sessions. Before a full build or a tour see what runs, and wait if somebody is at it:

```bash
ps -eo pid,etimes,rss,args | grep -E "[b]uild.py|[g]odot-mono"
```

Stop only programs that you started, by their id. The game or Blender in this list may be the maintainer's.

Run builds in the background and wait for their end, not for a name in the list of processes. Pictures from before the end of a run are
those of the last one.

**Look at in the game:** both directions (`"turned":true`), a curve, wheels that roll with the ground, glass, from close, from far, at
least one coach behind it, both cabs, and every control with real clicks and drags. `-- --wear 0.8` shows a dirty vehicle, `--wear 0` a
clean one, without it as the players see it. Frame rates of the class 193: about 55 in the cab at 1600 × 1000.

**Publishing**, only after the maintainer's yes:

1. Changes of the game first, merged and green. If the format changed, set `TOOL` in `check.yml` and `publish.yml` to that commit.
2. Pull request here. The action checks it in half a minute. Merge.
3. Merging starts "Publish". Then look at the release `trains` and at the page "Vehicles" in the game: is the vehicle there, with the
   right pictures?

Several vehicles at once: everybody touches only their own folders in `vehicles/` and `sources/`. The sentence in the `README.md` about
which vehicles have a model will conflict; take the current `main` in before you merge.

## 8. Mistakes and how to avoid them

| Mistake | Better |
| --- | --- |
| Built the first cab from the desk photos and forgot what is beside, below and behind | List what is on all six sides of the room before you start |
| Showed the first cab with flat colours | Bake and texture before you show anything; the first impression was "plastic" |
| Asked Commons too fast and ignored `Retry-After` | The script below waits |
| Showed the first cab without having dragged a lever with the mouse; small ones did not work | Click and drag every control, and say which ones you did not try |
| A test that showed nothing: "Neutral does not work" | The train was rolling. Hold it with the parking brake |
| Tested whether glass casts shadows only for one kind of transparency; the game uses another one for glTF | Look at the result in the picture, not only at the setting |
| `git checkout -- Drive.cs` after a tour would also throw away your own changes in it | Commit first; `tour.sh` refuses otherwise |
| Overlapped a tour with putting pictures together, and judged old ones | Wait for the end of the run, delete old pictures first |
| Photographed the cab with the camera of the tour while the game was in the outside view: the screens showed garbage | Screens are only drawn while the player sits in the cab: `_cameras.Toggle()` first |
| `git commit --amend` with a placeholder as message | Look at `git log` after every commit |
| `"tread"` was twice in `MATERIALS` of `scene.py`, so the gratings above the buffers silently turned from dark steel into the light metal plate of the cab. Noticed only after the model was published; the plate is called `chequer` now | Look at the outside again after changing the cab, and search for names that occur twice |
| Merged with previews missing in the list of downloads | Open the page of downloads in the game after publishing |
| One of about ten starts of the game ended without pictures and without an error. The reason is unknown | Count the pictures after a tour, and start again |
| The app was closed during a build and a tour; test code stayed in `game/scripts` | `git status` first when you continue |

What is still not right in the class 193, so do not take it as a pattern: the lamps do not glow, the place of the tail light is an
estimate, the rear wall of the cab is partly an estimate, no Czech speaker has read the Czech texts, and nobody checked the invented
numbers against real locomotives.

## 9. Tools to copy

These lived outside the repository while the class 193 was made. They are shortened here, and were tried in this form.

### commons.py

Lists and fetches pictures of Wikimedia Commons and writes their sources down. There is no Python outside of Blender on this computer, so:

```bash
nix run nixpkgs#python3 -- commons.py sub "Category:DBAG Class 101"
```

```bash
nix run nixpkgs#python3 -- commons.py get ~/code/weltgleis-references/class-101/commons "File:…jpg"
```

```python
"""List or fetch pictures of Wikimedia Commons, slowly enough.
commons.py sub "Category:Siemens Vectron" | files "Category:..." | search "words" | get <folder> "File:..." ..."""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

def get(url):
    for n in range(6):
        time.sleep(2 if "/w/api.php" in url else 12)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ReferenceCollector/1.0 (generic client)"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or n == 5: raise
            time.sleep(int(e.headers.get("Retry-After") or 60) + 10)

def api(**k):
    r = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({**k, "action": "query", "format": "json"})))
    if "query" not in r: raise SystemExit(str(r)[:200])
    return r["query"]

what, *args = sys.argv[1:]
if what in ("sub", "files"):
    for m in api(list="categorymembers", cmtitle=args[0], cmlimit=500, cmtype="subcat" if what == "sub" else "file")["categorymembers"]: print(m["title"])
elif what == "search":
    for m in api(list="search", srsearch=args[0], srnamespace=6, srlimit=30)["search"]: print(m["title"])
else:
    folder = args[0]; os.makedirs(folder, exist_ok=True)
    for title in args[1:]:
        name = re.sub(r"[^\w.\-]+", "_", title[5:])
        if os.path.exists(f"{folder}/{name}"): continue
        i = next(iter(api(titles=title, prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=1920)["pages"].values()))["imageinfo"][0]
        open(f"{folder}/{name}", "wb").write(get(i.get("thumburl") or i["url"]))
        licence = i["extmetadata"].get("LicenseShortName", {}).get("value", "?")
        open(f"{folder}/../SOURCES.md", "a").write(f"- {os.path.basename(os.path.abspath(folder))}/{name}: {i['descriptionurl']} ({licence})\n")
        print(name)
```

### look.py

The cameras are those for a locomotive of 19 m; move them for yours.

```python
"""blender --background model.blend --python look.py -- <folder> <view>...   Pictures with EEVEE, a few seconds each."""
import sys
from math import radians
import bpy
from mathutils import Vector

# name: camera, target, focal length in mm (or ("o", metres across) for a view without perspective), size of the picture
VIEWS = {
    "front": ((0, -19.5, 1.75), (0, -9, 2.02), 76, (1275, 1700)),
    "low": ((-0.25, -12.35, 1.45), (-0.05, -9.0, 2.02), 29, (1275, 1700)),
    "quarter": ((8.5, -17.5, 3.2), (0, -6.0, 2.0), 45, (1700, 1200)),
    "side": ((80, 0, 2.2), (0, 0, 2.2), ("o", 20), (2000, 520)),
    "roof": ((4.2, -9, 8.0), (0, -2.8, 3.7), 35, (1800, 1200)),
    "bogie": ((7.5, -4.75, 1.0), (0, -4.75, 0.75), 60, (1900, 900)),
    "buffers": ((1.6, -12.2, 1.5), (0.2, -9.2, 0.95), 42, (1600, 1100)),
    "driver": ((-0.62, -7.47, 2.88), (-0.62, -8.3, 2.60), 20, (1700, 1150)),
}
folder, *names = sys.argv[sys.argv.index("--") + 1:]
s = bpy.context.scene
s.render.engine, s.eevee.taa_render_samples = "BLENDER_EEVEE", 48
w = s.world = bpy.data.worlds.new("sky")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.82, 0.92, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.75
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.rotation_euler = 3.2, (radians(48), 0, radians(-35))
camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
for o in (sun, camera): s.collection.objects.link(o)
s.camera, camera.data.clip_start, camera.data.clip_end = camera, 0.02, 500
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, -0.18))
bpy.context.object.data.materials.append(bpy.data.materials.new("ground"))
bpy.data.materials["ground"].node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.22, 0.2, 0.18, 1)
for name in names:
    at, to, lens, (s.render.resolution_x, s.render.resolution_y) = VIEWS[name]
    camera.location = at
    camera.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO" if isinstance(lens, tuple) else "PERSP"
    if isinstance(lens, tuple): camera.data.ortho_scale = lens[1]
    else: camera.data.lens = lens
    s.render.filepath = f"{folder}/{name}.png"
    bpy.ops.render.render(write_still=True)
```

### DriveTour.cs and tour.sh

A camera flight in the running game. Both files lie beside each other outside of the repository; `tour.sh` puts the C# file into the game,
and takes it out again at the end. `WEAR="--wear 0.8" bash tour.sh …` hands more options to the game. Its cameras follow the first
vehicle, in the coordinates of Blender; put a locomotive in front of a coach and move the camera back: behind a locomotive of 19 m the
middle of a coach of 26.4 m is at y = 22.7.

```csharp
using System.Threading.Tasks;
using Godot;
namespace Weltgleis.Game;

public partial class Drive
{
    private async Task Tour(string directory)
    {
        System.IO.Directory.CreateDirectory(directory);
        await ToSignal(GetTree().CreateTimer(3), SceneTreeTimer.SignalName.Timeout);
        _hud.Visible = false;
        _train.SetSpeed(0);
        var camera = new Camera3D { Near = 0.05f, Far = 6000 };
        _trainView.LeadBody.AddChild(camera);
        // Places as in Blender: front towards -Y, metres above the rails.
        async Task Shot(string name, Vector3 from, Vector3 to, float fov)
        {
            static Vector3 P(Vector3 b) => new(-b.X, b.Z, b.Y);
            (camera.Fov, camera.Transform, camera.Current) = (fov, new(Basis.LookingAt(P(to) - P(from), Vector3.Up), P(from)), true);
            await ToSignal(GetTree().CreateTimer(1.2), SceneTreeTimer.SignalName.Timeout);
            await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
            GetViewport().GetTexture().GetImage().SavePng($"{directory}/{name}.png");
        }
        await Shot("1-left", new(13f, -17f, 3.2f), new(0f, -1.6f, 2.0f), 34);
        await Shot("2-front", new(1.6f, -16f, 2.4f), new(0f, -8.8f, 2.2f), 32);
        await Shot("3-buffers", new(0.3f, -12.2f, 1.5f), new(0f, -9.4f, 1.15f), 46);
        await Shot("4-frame", new(5.5f, -4.6f, 1.9f), new(1.4f, -4.0f, 1.6f), 50);
        await Shot("5-roof", new(7f, -13f, 8f), new(0f, -5f, 3.0f), 45);
        await Shot("6-second-vehicle", new(12f, 14f, 3.0f), new(0f, 21f, 2.0f), 45);
        // The screens of a cab are only drawn while the player sits in it.
        _cameras.Toggle();
        await ToSignal(GetTree().CreateTimer(2.5), SceneTreeTimer.SignalName.Timeout);
        await Shot("7-driver", new(-.62f, -7.47f, 2.88f), new(-.62f, -8.5f, 2.65f), 66);
        GD.Print($"FPS {Engine.GetFramesPerSecond()}, {Performance.GetMonitor(Performance.Monitor.RenderVideoMemUsed) / 1e6:0} MB of video memory");
        GetTree().Quit();
    }
}
```

```bash
# tour.sh <folder with vehicles> <route> <folder for the pictures>   Run it in your own worktree of weltgleis.
set -e
: "${XDG_DATA_HOME:?set it to a folder of your own}"
[ -z "$(git status --porcelain game/scripts/Drive.cs)" ] || { echo "Commit Drive.cs first"; exit 1; }
trap 'rm -f game/scripts/DriveTour.cs game/scripts/DriveTour.cs.uid; git checkout -- game/scripts/Drive.cs' EXIT
cp "$(dirname "$0")/DriveTour.cs" game/scripts/
sed -i '/Main.Option("--screenshots") is/a\        if (Main.Option("--tour") is { } tourTo) _ = Tour(tourTo);' game/scripts/Drive.cs
nix develop -c dotnet build game --verbosity quiet
timeout 300 nix develop -c godot-mono --path game --resolution 1600x1000 -- --vehicles "$1" --route "$2" --tour "$3" $WEAR 2>&1 | grep -iE "error|exception|FPS" || true
ls "$3"
```
