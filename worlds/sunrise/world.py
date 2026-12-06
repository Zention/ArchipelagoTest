from collections.abc import Mapping
from typing import Any, ClassVar

import settings
from worlds.AutoWorld import World

from . import data, items, locations, regions, rules, web_world
from . import options as sunrise_options


class SunriseSettings(settings.Group):
    class SunriseDirectory(settings.OptionalUserFolderPath):
        """
        The Sunrise folder, <Destiny 2>/bin/x64/Sunrise. The Sunrise Client exchanges files with
        the game in its archipelago folder.
        """

        description = "Sunrise folder"

    sunrise_directory: SunriseDirectory = SunriseDirectory("")


class SunriseWorld(World):
    """
    Sunrise is an offline preservation mod for Destiny 2. Red War missions, strikes, adventures,
    Lost Sectors and public events are checks; destination access, subclasses and gear are items.
    """

    game = "Sunrise"
    web = web_world.SunriseWebWorld()
    options_dataclass = sunrise_options.SunriseOptions
    options: sunrise_options.SunriseOptions
    settings: ClassVar[SunriseSettings]

    location_name_to_id = locations.LOCATION_NAME_TO_ID
    item_name_to_id = items.ITEM_NAME_TO_ID
    location_name_groups = locations.LOCATION_NAME_GROUPS
    item_name_groups = items.ITEM_NAME_GROUPS
    origin_region_name = locations.ORIGIN

    topology_present: ClassVar[bool] = True

    active_destinations: list[str]
    starting_destination: str | None

    def generate_early(self) -> None:
        # A destination is only in the seed when the options give it a check; the Red War's four
        # are always in, because the finale needs them.
        used = {region for _, region in locations.selected_locations(self)} | set(rules.RED_WAR_DESTINATIONS)
        self.active_destinations = [d.name for d in data.DESTINATIONS if d.name in used]

        choice = self.options.starting_destination
        if choice == choice.option_european_dead_zone:
            self.starting_destination = data.EDZ
        elif choice == choice.option_random_destination:
            self.starting_destination = self.random.choice(self.active_destinations)
        else:
            self.starting_destination = None

    def create_regions(self) -> None:
        regions.create_and_connect_regions(self)
        locations.create_all_locations(self)

    def set_rules(self) -> None:
        rules.set_all_rules(self)

    def create_items(self) -> None:
        items.create_all_items(self)

    def create_item(self, name: str) -> items.SunriseItem:
        return items.create_item(self, name)

    def get_filler_item_name(self) -> str:
        return items.random_filler_name(self)

    def fill_slot_data(self) -> Mapping[str, Any]:
        return {
            **self.options.as_dict("story_order", "subclasses_required"),
            "starting_destination": self.starting_destination,
            "destinations": self.active_destinations,
        }
