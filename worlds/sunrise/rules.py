from __future__ import annotations

from typing import TYPE_CHECKING

from rule_builder.rules import Has, HasAll, HasAny, Rule, True_

from . import data
from .locations import GOAL_EVENT, VICTORY
from .regions import entrance_name

if TYPE_CHECKING:
    from .world import SunriseWorld

# The four destinations the Red War sends you to; the finale needs all of them.
RED_WAR_DESTINATIONS = tuple(
    dict.fromkeys(activity.destination for activity in data.RED_WAR if activity.destination)
)


def access(destinations: tuple[str, ...] | list[str]) -> Rule:
    names = [data.access_item_name(destination) for destination in destinations]
    return HasAll(*names) if names else True_()


def set_all_rules(world: SunriseWorld) -> None:
    combat_ready: Rule = HasAny(*data.SUBCLASSES) if world.options.subclasses_required else True_()

    for destination in world.active_destinations:
        world.set_rule(
            world.get_entrance(entrance_name(destination)),
            Has(data.access_item_name(destination)) & combat_ready,
        )

    finale = access(RED_WAR_DESTINATIONS) & combat_ready
    visited: list[str] = []
    for activity in data.RED_WAR:
        if activity.name in data.RED_WAR_PROLOGUE:
            continue
        location = world.get_location(data.red_war_location_name(activity))
        if activity.destination is None:
            world.set_rule(location, finale)
        elif world.options.story_order:
            world.set_rule(location, access(visited))
        if activity.destination and activity.destination not in visited:
            visited.append(activity.destination)

    world.set_rule(world.get_location(GOAL_EVENT), finale)
    world.set_completion_rule(Has(VICTORY))
