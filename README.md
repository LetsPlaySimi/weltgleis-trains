# weltgleis-trains

Locomotives, coaches and wagons for [Weltgleis](https://github.com/LetsPlaySimi/weltgleis), the open source train simulator.

## I want to drive

You do not need anything from this page. Open "Vehicles" in the main menu of the game and choose what you want to have, livery by livery. Then click a route and put your train together.

## How it works

Every folder in `vehicles/` is one vehicle:

| File | Content |
| --- | --- |
| `model.glb` | The 3D model with its textures |
| `vehicle.json` | Name, kind, authors, licence |
| `physics.json` | Mass, brakes, drive, measures |
| `sounds.json`, `sounds/` | How it sounds, and real recordings of that (can be left out) |
| `liveries/<id>/` | One way it is painted: `livery.json`, the textures that it replaces in the model, and pictures from the side |

The game shows a vehicle without a `model.glb` as a coloured box.

`sources/<id>/` has what a model is made from, such as scripts or Blender files. It is not in the archives that players download.

The format, and how to make a model in Blender, is described [in the main repository](https://github.com/LetsPlaySimi/weltgleis/blob/main/docs/train-format.md). [Sounds](https://github.com/LetsPlaySimi/weltgleis/blob/main/docs/sound.md) have a page of their own.
How the class 193 was made, from the first photo to the published vehicle, with all that was learned on the way, is in the [modelling guide](docs/modelling-guide.md).
How a vehicle gets its sound, and what was learned about recordings, is in the [sound guide](docs/sound-guide.md).

After every change on `main`, a GitHub Action puts vehicles and liveries into archives and uploads them with an index to the release [`trains`](https://github.com/LetsPlaySimi/weltgleis-trains/releases/tag/trains). Do not edit the release by hand: the next change replaces it.

## Licences

See [LICENSE.md](LICENSE.md). In short: every vehicle and every livery has a free licence, which is in its file.
