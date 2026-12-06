from dataclasses import dataclass

from Options import Choice, DefaultOnToggle, OptionGroup, PerGameCommonOptions, Range, Toggle


class StartingDestination(Choice):
    """
    The destination you can already travel to when the seed starts.
    "none" leaves only the three Red War prologue missions open at the start.
    "random_destination" picks one destination that has checks under your other options.
    """

    display_name = "Starting Destination"
    option_none = 0
    option_european_dead_zone = 1
    option_random_destination = 2
    default = option_european_dead_zone


class StoryOrder(DefaultOnToggle):
    """
    The Red War missions open in story order: each one also needs the access items of every
    destination the missions before it are on.
    """

    display_name = "Red War Story Order"


class SubclassesRequired(DefaultOnToggle):
    """
    You need at least one subclass before logic expects anything past the Red War prologue.
    Subclasses are always in the pool; this only decides whether they are progression.
    """

    display_name = "Subclasses Required"


class IncludeStrikes(DefaultOnToggle):
    """Completing a strike is a check."""

    display_name = "Include Strikes"


class IncludeAdventures(DefaultOnToggle):
    """Completing an adventure is a check."""

    display_name = "Include Adventures"


class IncludeLostSectors(DefaultOnToggle):
    """Clearing a Lost Sector is a check."""

    display_name = "Include Lost Sectors"


class IncludePublicEvents(Toggle):
    """
    Completing each kind of public event on a destination is a check.
    Off by default: events run on a schedule, so these checks can mean waiting.
    """

    display_name = "Include Public Events"


class ExoticCount(Range):
    """How many random exotics (weapons and armor, split evenly) are in the pool."""

    display_name = "Exotic Count"
    range_start = 0
    range_end = 20
    default = 8


@dataclass
class SunriseOptions(PerGameCommonOptions):
    starting_destination: StartingDestination
    story_order: StoryOrder
    subclasses_required: SubclassesRequired
    include_strikes: IncludeStrikes
    include_adventures: IncludeAdventures
    include_lost_sectors: IncludeLostSectors
    include_public_events: IncludePublicEvents
    exotic_count: ExoticCount


option_groups = [
    OptionGroup("Progression", [StartingDestination, StoryOrder, SubclassesRequired]),
    OptionGroup("Checks", [IncludeStrikes, IncludeAdventures, IncludeLostSectors, IncludePublicEvents]),
    OptionGroup("Items", [ExoticCount]),
]
