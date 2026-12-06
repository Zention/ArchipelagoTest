from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Region

from .locations import ORIGIN

if TYPE_CHECKING:
    from .world import SunriseWorld


def entrance_name(destination: str) -> str:
    return f"{ORIGIN} to {destination}"


def create_and_connect_regions(world: SunriseWorld) -> None:
    """Orbit holds the prologue and finale; each active destination hangs off it."""
    orbit = Region(ORIGIN, world.player, world.multiworld)
    world.multiworld.regions.append(orbit)
    for destination in world.active_destinations:
        region = Region(destination, world.player, world.multiworld)
        world.multiworld.regions.append(region)
        orbit.connect(region, entrance_name(destination))
