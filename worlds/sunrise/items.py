from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Item, ItemClassification

from . import data

if TYPE_CHECKING:
    from .world import SunriseWorld

ITEM_NAME_TO_ID = data.ITEM_IDS

ITEM_NAME_GROUPS = {
    "Destination Access": {data.access_item_name(destination.name) for destination in data.DESTINATIONS},
    "Subclasses": set(data.SUBCLASSES),
    "Exotics": {data.EXOTIC_WEAPON, data.EXOTIC_ARMOR},
}

FILLER_ITEMS = (data.LEGENDARY_WEAPON, data.LEGENDARY_ARMOR, data.GLIMMER)


class SunriseItem(Item):
    game = "Sunrise"


def classification_of(world: SunriseWorld, name: str) -> ItemClassification:
    if name in ITEM_NAME_GROUPS["Destination Access"]:
        return ItemClassification.progression
    if name in data.SUBCLASSES:
        if world.options.subclasses_required:
            return ItemClassification.progression | ItemClassification.useful
        return ItemClassification.useful
    if name in ITEM_NAME_GROUPS["Exotics"]:
        return ItemClassification.useful
    return ItemClassification.filler


def create_item(world: SunriseWorld, name: str) -> SunriseItem:
    return SunriseItem(name, classification_of(world, name), ITEM_NAME_TO_ID[name], world.player)


def random_filler_name(world: SunriseWorld) -> str:
    return world.random.choice(FILLER_ITEMS)


def create_all_items(world: SunriseWorld) -> None:
    pool: list[Item] = []

    for destination in world.active_destinations:
        name = data.access_item_name(destination)
        if destination == world.starting_destination:
            world.push_precollected(world.create_item(name))
        else:
            pool.append(world.create_item(name))

    pool += [world.create_item(subclass) for subclass in data.SUBCLASSES]

    slots = len(world.multiworld.get_unfilled_locations(world.player))
    # A small check pool can hold fewer exotics than the option asks for.
    exotics = min(world.options.exotic_count.value, slots - len(pool))
    for index in range(exotics):
        pool.append(world.create_item(data.EXOTIC_WEAPON if index % 2 == 0 else data.EXOTIC_ARMOR))

    pool += [world.create_filler() for _ in range(slots - len(pool))]
    world.multiworld.itempool += pool
