"""
The file side of the Sunrise client: everything except the network connection.

Sunrise and this client share two JSON files in `<Destiny 2>/bin/x64/Sunrise/archipelago/`:

- `client.json`, written here: the slot this client is connected to and every item received so
  far, in order, translated into game actions.
- `game.json`, written by Sunrise: the milestones the game reported, how many items it applied,
  and the items it could not apply.

Sunrise knows nothing about Archipelago ids. This module translates both ways using `data.py`.
"""

from __future__ import annotations

import json
import os
import random
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .. import data

PROTOCOL = 1
BRIDGE_FOLDER = "archipelago"
CLIENT_FILE = "client.json"
GAME_FILE = "game.json"
GEAR_FILE = "gear.json"

GOAL_MILESTONE = data.activity_milestone(next(a for a in data.RED_WAR if a.name == data.RED_WAR_FINALE))

ITEM_ID_TO_NAME = {item_id: name for name, item_id in data.ITEM_IDS.items()}

# Gear items draw from pools of item hashes the player supplies in `gear.json`, because the hashes
# depend on the game build Sunrise runs. Glimmer is one fixed grant.
GEAR_POOLS = {
    data.EXOTIC_WEAPON: "exotic_weapons",
    data.EXOTIC_ARMOR: "exotic_armor",
    data.LEGENDARY_WEAPON: "legendary_weapons",
    data.LEGENDARY_ARMOR: "legendary_armor",
}
DEFAULT_GEAR: dict[str, Any] = {
    "exotic_weapons": [],
    "exotic_armor": [],
    "legendary_weapons": [],
    "legendary_armor": [],
    "glimmer": {"item_hash": 0, "quantity": 1000},
}


def milestone_locations() -> dict[str, int]:
    """Every milestone key the world has a location for."""
    locations = {data.activity_milestone(a): a.id for a in (*data.RED_WAR, *data.STRIKES, *data.ADVENTURES)}
    locations.update({data.lost_sector_milestone(s): s.id for s in data.LOST_SECTORS})
    locations.update({data.public_event_milestone(e): e.id for e in data.PUBLIC_EVENTS})
    return locations


MILESTONE_LOCATIONS = milestone_locations()


@dataclass
class GearPools:
    pools: dict[str, list[int]] = field(default_factory=dict)
    glimmer_hash: int = 0
    glimmer_quantity: int = 1000

    @classmethod
    def from_json(cls, raw: Mapping[str, Any]) -> GearPools:
        pools = {}
        for key in GEAR_POOLS.values():
            values = raw.get(key, [])
            if not isinstance(values, list) or not all(isinstance(v, int) and 0 < v < 2**32 for v in values):
                raise ValueError(f"{key} must be a list of item hashes")
            pools[key] = values
        glimmer = raw.get("glimmer", {})
        return cls(pools, int(glimmer.get("item_hash", 0)), int(glimmer.get("quantity", 1000)))


@dataclass
class GameReport:
    """What `game.json` says. Missing or unreadable files read as an empty report."""

    seed: str = ""
    applied: int = 0
    status: str = ""
    milestones: list[str] = field(default_factory=list)
    unlocks: list[str] = field(default_factory=list)
    failures: list[dict[str, Any]] = field(default_factory=list)


def bridge_directory(sunrise_directory: str | os.PathLike[str]) -> Path:
    return Path(sunrise_directory) / BRIDGE_FOLDER


def slot_seed(seed_name: str, team: int, slot: int) -> str:
    """One string per multiworld slot; Sunrise starts its state over when it changes."""
    return f"{seed_name}:{team}:{slot}"


def action_for(item_id: int, seed: str, index: int, gear: GearPools) -> dict[str, Any]:
    """
    The game action for one received item. Gear draws are seeded by slot and item index, so
    rewriting the list never changes an item the game already applied.
    """
    name = ITEM_ID_TO_NAME.get(item_id)
    if name is None:
        return {"action": "none", "name": f"unknown item {item_id}"}
    for destination in data.DESTINATIONS:
        if name == data.access_item_name(destination.name):
            return {"action": "unlock", "key": data.destination_unlock_key(destination.name), "name": name}
    if name in data.SUBCLASSES:
        return {"action": "unlock", "key": data.subclass_unlock_key(name), "name": name}
    if name == data.GLIMMER:
        if gear.glimmer_hash:
            return {
                "action": "grant_item",
                "item_hash": gear.glimmer_hash,
                "quantity": gear.glimmer_quantity,
                "name": name,
            }
        return {"action": "none", "name": name}
    pool = gear.pools.get(GEAR_POOLS.get(name, ""), [])
    if not pool:
        return {"action": "none", "name": name}
    item_hash = random.Random(f"{seed}:{index}").choice(pool)
    return {"action": "grant_item", "item_hash": item_hash, "quantity": 1, "name": name}


def client_document(seed: str, item_ids: Sequence[int], gear: GearPools) -> dict[str, Any]:
    return {
        "protocol": PROTOCOL,
        "seed": seed,
        "items": [action_for(item_id, seed, index, gear) for index, item_id in enumerate(item_ids)],
    }


def write_json_atomically(path: Path, document: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(document, indent=2), encoding="utf-8")
    os.replace(temporary, path)


def read_game_report(directory: Path) -> GameReport:
    try:
        raw = json.loads((directory / GAME_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return GameReport()
    if not isinstance(raw, dict) or raw.get("protocol") != PROTOCOL:
        return GameReport()
    return GameReport(
        seed=str(raw.get("seed", "")),
        applied=int(raw.get("applied", 0)),
        status=str(raw.get("status", "")),
        milestones=[m for m in raw.get("milestones", []) if isinstance(m, str)],
        unlocks=[u for u in raw.get("unlocks", []) if isinstance(u, str)],
        failures=[f for f in raw.get("failures", []) if isinstance(f, dict)],
    )


def read_gear(directory: Path) -> GearPools:
    """Reads `gear.json`, writing an empty template the first time."""
    path = directory / GEAR_FILE
    if not path.exists():
        write_json_atomically(path, DEFAULT_GEAR)
    return GearPools.from_json(json.loads(path.read_text(encoding="utf-8")))


def locations_for(milestones: Iterable[str]) -> set[int]:
    return {MILESTONE_LOCATIONS[m] for m in milestones if m in MILESTONE_LOCATIONS}
