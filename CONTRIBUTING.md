# Contributing

Open a pull request; one folder in `vehicles/` is one vehicle.

## Rules

- **Only what you may share.** Made by you, or under one of the licences CC0, CC BY or CC BY-SA 4.0. Nothing from other games.
- **No real brands or logos**, also not those of railways. Invent something: here, trains run for WB or Flexi-Train.
- **Numbers need a source** in a comment in `physics.json`. Say so where a value is an estimate.
- Everything is in English.

## Checking a vehicle yourself

With a copy of [weltgleis](https://github.com/LetsPlaySimi/weltgleis) and the .NET 10 SDK:

```bash
dotnet run --project ../weltgleis/tools/Weltgleis.Packs -- check-trains vehicles/my-vehicle
```

## For maintainers

- Merging publishes. To take a vehicle or livery back, delete its folder; it then also disappears from the computers of the players.
- The workflows use a fixed version of the main repository. When the format changes, change `TOOL` in both of them.
- A release holds at most 1000 files.
