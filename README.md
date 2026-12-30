# weltgleis-trains

Locomotives, coaches and wagons for [Weltgleis](https://github.com/LetsPlaySimi/weltgleis), the open source train simulator.

## I want to drive

You do not need anything from this page. Open "Vehicles" in the main menu of the game and choose what you want to have, livery by livery. Then click a route and put your train together.

## How it works

Every folder in `vehicles/` is one vehicle:

| File | Content |
| --- | --- |
| `vehicle.json` | Name, kind, authors, licence |
| `physics.json` | Mass, brakes, drive, measures |
| `liveries/<id>/livery.json` | One way it is painted |

The format is described [in the main repository](https://github.com/LetsPlaySimi/weltgleis/blob/main/docs/train-format.md).

After every change on `main`, a GitHub Action puts vehicles and liveries into archives and uploads them with an index to the release [`trains`](https://github.com/LetsPlaySimi/weltgleis-trains/releases/tag/trains). Do not edit the release by hand: the next change replaces it.

## Licences

See [LICENSE.md](LICENSE.md). In short: every vehicle and every livery has a free licence, which is in its file.
