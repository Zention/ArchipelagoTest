from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Location

from . import data
from .items import SunriseItem

if TYPE_CHECKING:
    from .world import SunriseWorld

ORIGIN = "Orbit"
GOAL_EVENT = "Ghaul Defeated"
VICTORY = "Victory"

LOCATION_NAME_TO_ID: dict[str, int] = {
    **{data.red_war_location_name(activity): activity.id for activity in data.RED_WAR},
    **{data.strike_location_name(activity): activity.id for activity in data.STRIKES},
    **{data.adventure_location_name(activity): activity.id for activity in data.ADVENTURES},
    **{data.lost_sector_location_name(sector): sector.id for sector in data.LOST_SECTORS},
    **{data.public_event_location_name(event): event.id for event in data.PUBLIC_EVENTS},
}

LOCATION_NAME_GROUPS = {
    "Red War": {data.red_war_location_name(activity) for activity in data.RED_WAR},
    "Strikes": {data.strike_location_name(activity) for activity in data.STRIKES},
    "Adventures": {data.adventure_location_name(activity) for activity in data.ADVENTURES},
    "Lost Sectors": {data.lost_sector_location_name(sector) for sector in data.LOST_SECTORS},
    "Public Events": {data.public_event_location_name(event) for event in data.PUBLIC_EVENTS},
}


class SunriseLocation(Location):
    game = "Sunrise"


def selected_locations(world: SunriseWorld) -> list[tuple[str, str]]:
    """Every location the options include, as (location name, region name)."""
    selected = [
        (data.red_war_location_name(activity), activity.destination or ORIGIN) for activity in data.RED_WAR
    ]
    if world.options.include_strikes:
        selected += [(data.strike_location_name(a), a.destination or ORIGIN) for a in data.STRIKES]
    if world.options.include_adventures:
        selected += [(data.adventure_location_name(a), a.destination or ORIGIN) for a in data.ADVENTURES]
    if world.options.include_lost_sectors:
        selected += [(data.lost_sector_location_name(s), s.destination) for s in data.LOST_SECTORS]
    if world.options.include_public_events:
        selected += [(data.public_event_location_name(e), e.destination) for e in data.PUBLIC_EVENTS]
    return selected


def create_all_locations(world: SunriseWorld) -> None:
    for name, region_name in selected_locations(world):
        region = world.get_region(region_name)
        region.locations.append(SunriseLocation(world.player, name, LOCATION_NAME_TO_ID[name], region))

    world.get_region(ORIGIN).add_event(
        GOAL_EVENT, VICTORY, location_type=SunriseLocation, item_type=SunriseItem
    )
