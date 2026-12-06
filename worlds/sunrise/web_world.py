from BaseClasses import Tutorial
from worlds.AutoWorld import WebWorld

from .options import option_groups


class SunriseWebWorld(WebWorld):
    game = "Sunrise"
    theme = "stone"

    setup_en = Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up Sunrise for MultiWorld.",
        "English",
        "setup_en.md",
        "setup/en",
        ["zention"],
    )
    tutorials = [setup_en]
    option_groups = option_groups
