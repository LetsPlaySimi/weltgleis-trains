# Contributing

Open a pull request; one folder in `vehicles/` is one vehicle. [This page](https://github.com/LetsPlaySimi/weltgleis/blob/main/docs/train-format.md) says how to make a model in Blender, how to try it out in the game, and how to add a livery with nothing but a repainted texture.
The [modelling guide](docs/modelling-guide.md) tells how the first model was made, what makes one look good, and which mistakes to avoid. The [sound guide](docs/sound-guide.md) does the same for sounds.

## Rules

- **Only what you may share.** Made by you, or under one of the licences CC0, CC BY or CC BY-SA 4.0. Nothing from other games.
- **No real brands or logos**, also not those of railways. Invent something: here, trains run for WB or Flexi-Train.
- **Models of other people** need a free licence that says so on the page they are from. Put that page into `source` in `vehicle.json`.
- **Sounds are real recordings**, nothing synthetic, and nothing without a free licence on the page where its author published it. Every file has its author, page and licence in `sounds.json`.
- **Numbers need a source** in a comment in `physics.json`. Say so where a value is an estimate.
- Everything is in English.

## Sizes

| | At most |
| --- | --- |
| Model | 40 MB, 150 000 triangles |
| Texture | 4096 x 4096 pixels |
| One livery | 60 MB |
| All sounds of a vehicle | 20 MB |

## Checking a vehicle yourself

With a copy of [weltgleis](https://github.com/LetsPlaySimi/weltgleis) and the .NET 10 SDK:

```bash
dotnet run --project ../weltgleis/tools/Weltgleis.Packs -- check-trains vehicles/my-vehicle
```

## For maintainers

- Merging publishes. To take a vehicle or livery back, delete its folder; it then also disappears from the computers of the players.
- The workflows use a fixed version of the main repository. When the format changes, change `TOOL` in both of them.
- A release holds at most 1000 files.
