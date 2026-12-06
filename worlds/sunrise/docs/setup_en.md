# Sunrise Setup Guide

## Required software

- Destiny 2 with [Sunrise](https://projectsunrise.dev/guides/installing/) installed, in a build
  that has the Archipelago bridge
- [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases)

## Status

Early. Completing missions, Lost Sectors and public events sends checks, and random gear can be
granted. Destination and subclass items are recorded by the game but do not lock anything yet,
so for now the logic is on your honor.

## Turning on the bridge in Sunrise

In `<Destiny 2>/bin/x64/Sunrise/settings.json`, set `archipelago` to `true` in the `core` section:

```json
"core": {
    "archipelago": true
}
```

Sunrise then exchanges files with the client in `<Destiny 2>/bin/x64/Sunrise/archipelago/`.

## Connecting

1. Open the Archipelago Launcher and start "Sunrise Client".
2. Connect to the room with your slot name.
3. Tell the client where Sunrise is: `/sunrise_dir <Destiny 2>/bin/x64/Sunrise`. You can also set
   `sunrise_options: sunrise_directory` in `host.yaml`, or pass `--sunrise-dir`.
4. Play. `/sunrise` shows what the game last reported.

Items are applied to the character you are playing, one at a time, once one is loaded.

## Gear

Random weapons and armor are drawn from item hashes you list in
`<Destiny 2>/bin/x64/Sunrise/archipelago/gear.json`. The client writes an empty one the first time
it starts:

```json
{
  "exotic_weapons": [],
  "exotic_armor": [],
  "legendary_weapons": [],
  "legendary_armor": [],
  "glimmer": {"item_hash": 0, "quantity": 1000}
}
```

Fill the lists with inventory item hashes from your game build. While a list is empty, its items
grant nothing. An item the game refuses is skipped and listed by `/sunrise`.
