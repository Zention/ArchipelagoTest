"""
Static game data for the Sunrise world.

This module has no Archipelago imports on purpose: the Sunrise client (still to be written) can
import it to translate what the game reports into location IDs, and received item IDs into grants.

Every location carries the key the game side reports:
- activities: the SunriseMissions script name, which is also the activity name
  (`context:complete_mission{}` ends them).
- Lost Sectors: the freeroam script plus the region index its `sectors.lua` keys the sector by.
- public events: the freeroam script plus the `lib.public_events.<module>` it runs.

IDs are grouped in blocks of 1000 per kind. Never renumber an ID once a release has shipped:
existing multiworlds and saves refer to them.
"""

from __future__ import annotations

from typing import NamedTuple


class Destination(NamedTuple):
    name: str
    """Region name, and the stem of its access item and its location names."""
    freeroam: str | None
    """SunriseMissions freeroam script for this destination, if one exists."""


class Activity(NamedTuple):
    id: int
    name: str
    script: str
    destination: str | None
    """None for activities reachable from orbit with no destination key."""


class LostSector(NamedTuple):
    id: int
    name: str
    destination: str
    region_index: int


class PublicEvent(NamedTuple):
    id: int
    name: str
    destination: str
    module: str


EDZ = "European Dead Zone"
TITAN = "Titan"
NESSUS = "Nessus"
IO = "Io"
MERCURY = "Mercury"
MARS = "Mars"
TANGLED_SHORE = "Tangled Shore"
DREAMING_CITY = "Dreaming City"
MOON = "Moon"

DESTINATIONS: tuple[Destination, ...] = (
    Destination(EDZ, "edz_freeroam"),
    Destination(TITAN, "fleet_freeroam"),
    Destination(NESSUS, "planet_x_freeroam"),
    Destination(IO, "eden_freeroam"),
    Destination(MERCURY, "mercury_freeroam"),
    Destination(MARS, "polaris_freeroam"),
    Destination(TANGLED_SHORE, "tangled_shore_freeroam"),
    Destination(DREAMING_CITY, "dreaming_city_freeroam"),
    Destination(MOON, "luna_freeroam"),
)

# Short prefixes keep location names readable in trackers and hints.
DESTINATION_SHORT_NAMES = {
    EDZ: "EDZ",
    TITAN: "Titan",
    NESSUS: "Nessus",
    IO: "Io",
    MERCURY: "Mercury",
    MARS: "Mars",
    TANGLED_SHORE: "Tangled Shore",
    DREAMING_CITY: "Dreaming City",
    MOON: "Moon",
}


def access_item_name(destination: str) -> str:
    return f"{destination} Access"


# The Red War, in story order (SunriseMissions/RED_WAR.md). A destination of None means the
# mission is not in an open world: the prologue, and the finale on the Almighty and Ghaul's ship.
RED_WAR: tuple[Activity, ...] = (
    Activity(1001, "Homecoming", "mission_towerfall", None),
    Activity(1002, "Adieu", "mission_journey", None),
    Activity(1003, "Spark", "mission_rise", None),
    Activity(1004, "Combustion", "mission_deadzone", EDZ),
    Activity(1005, "Hope", "mission_vacancy", TITAN),
    Activity(1006, "Riptide", "mission_lights", TITAN),
    Activity(1007, "Utopia", "mission_reclamation", TITAN),
    Activity(1008, "Looped", "mission_prospect", NESSUS),
    Activity(1009, "Six", "mission_calculon", NESSUS),
    Activity(1010, "Sacrilege", "mission_leech", IO),
    Activity(1011, "Fury", "mission_heist", IO),
    Activity(1012, "Payback", "mission_thunder", EDZ),
    Activity(1013, "Unbroken", "mission_revenge", EDZ),
    Activity(1014, "Larceny", "mission_voyage", EDZ),
    Activity(1015, "1AU", "mission_ember", None),
    Activity(1016, "Chosen", "mission_reunion", None),
)

# The three missions before the first destination: playable with no destination key.
RED_WAR_PROLOGUE = ("Homecoming", "Adieu", "Spark")
RED_WAR_FINALE = "Chosen"

# Destinations of strikes and adventures come from the activities' in-game locations; the scripts
# themselves do not name them. Check these against the activity definitions.
STRIKES: tuple[Activity, ...] = (
    Activity(2001, "A Garden World", "strike_bond", NESSUS),
    Activity(2002, "Tree of Probabilities", "strike_pact", NESSUS),
    Activity(2003, "Strange Terrain", "strike_nokris", MARS),
)

ADVENTURES: tuple[Activity, ...] = (
    Activity(3001, "Hijacked", "adventure_rumba", NESSUS),
    Activity(3002, "Beyond Infinity", "adventure_vod", MERCURY),
    Activity(3003, "Deep Storage", "adventure_whisk", NESSUS),
    # The script carries no display name yet; rename once the activity is identified.
    Activity(3004, "EDZ Adventure (adventure_ginger)", "adventure_ginger", EDZ),
)

# Generated from each `<freeroam>/sectors.lua`: the comment above an entry names the sector and
# the entry's key is its region index.
LOST_SECTORS: tuple[LostSector, ...] = (
    LostSector(4001, "The Drain", EDZ, 32),
    LostSector(4002, "Whispered Falls", EDZ, 40),
    LostSector(4003, "Scavenger's Den", EDZ, 48),
    LostSector(4004, "Flooded Chasm", EDZ, 88),
    LostSector(4005, "The Pit", EDZ, 104),
    LostSector(4006, "Excavation Site XII", EDZ, 112),
    LostSector(4007, "Pathfinder's Crash", EDZ, 120),
    LostSector(4008, "The Weep", EDZ, 288),
    LostSector(4009, "Skydock IV", EDZ, 320),
    LostSector(4010, "The Quarry", EDZ, 328),
    LostSector(4011, "Atrium", EDZ, 416),
    LostSector(4012, "Terminus East", EDZ, 424),
    LostSector(4013, "Widow's Walk", EDZ, 432),
    LostSector(4014, "Cavern of Souls", EDZ, 456),
    LostSector(4015, "Hallowed Grove", EDZ, 464),
    LostSector(4016, "Shaft 13", EDZ, 472),
    LostSector(4017, "Methane Flush", TITAN, 24),
    LostSector(4018, "DS Quarters-2", TITAN, 64),
    LostSector(4019, "Cargo Bay 3", TITAN, 72),
    LostSector(4020, "The Rift", NESSUS, 40),
    LostSector(4021, "The Conflux", NESSUS, 96),
    LostSector(4022, "The Orrery", NESSUS, 112),
    LostSector(4023, "The Carrion Pit", NESSUS, 248),
    LostSector(4024, "Ancient's Haunt", NESSUS, 312),
    LostSector(4025, "Sanctum of Bones", IO, 40),
    LostSector(4026, "Aphix Conduit", IO, 48),
    LostSector(4027, "Grove of Ulan-Tan", IO, 144),
    LostSector(4028, "Pariah's Refuge", MERCURY, 128),
    LostSector(4029, "Core Terminus", MARS, 16),
    LostSector(4030, "Ma'adim Subterrane", MARS, 48),
    LostSector(4031, "Trapper's Cave", TANGLED_SHORE, 64),
    LostSector(4032, "Wolfship Turbine", TANGLED_SHORE, 80),
    LostSector(4033, "Kingship Dock", TANGLED_SHORE, 120),
    LostSector(4034, "The Empty Tank", TANGLED_SHORE, 128),
    LostSector(4035, "Shipyard AWO-43", TANGLED_SHORE, 152),
    LostSector(4036, "Bay of Drowned Wishes", DREAMING_CITY, 64),
    LostSector(4037, "Chamber of Starlight", DREAMING_CITY, 72),
    LostSector(4038, "Aphelion's Rest", DREAMING_CITY, 80),
    LostSector(4039, "K1 Logistics", MOON, 8),
    LostSector(4040, "K1 Revelation", MOON, 32),
    LostSector(4041, "K1 Crew Quarters", MOON, 80),
    LostSector(4042, "K1 Communion", MOON, 168),
)

# One check per event type a destination's `events.lua` runs. Rally is a flag, not an event.
PUBLIC_EVENTS: tuple[PublicEvent, ...] = (
    PublicEvent(5001, "Cabal Excavation", EDZ, "cabal_excavation"),
    PublicEvent(5002, "Injection Rig", EDZ, "injection_rig"),
    PublicEvent(5003, "Glimmer Extraction", EDZ, "glimmer_extraction"),
    PublicEvent(5004, "Ether Resupply", EDZ, "ether_resupply"),
    PublicEvent(5005, "Weapons Exchange", EDZ, "weapons_exchange"),
    PublicEvent(5006, "Witches' Ritual", TITAN, "witches_ritual"),
    PublicEvent(5007, "Ether Resupply", NESSUS, "ether_resupply"),
    PublicEvent(5008, "Spire Integration", NESSUS, "spire_integration"),
    PublicEvent(5009, "Spire Integration", IO, "spire_integration"),
    PublicEvent(5010, "Taken Blight", IO, "taken_blight"),
    PublicEvent(5011, "Injection Rig", MARS, "injection_rig"),
)


def red_war_location_name(activity: Activity) -> str:
    return f"Red War: {activity.name}"


def strike_location_name(activity: Activity) -> str:
    return f"Strike: {activity.name}"


def adventure_location_name(activity: Activity) -> str:
    return f"Adventure: {activity.name}"


def lost_sector_location_name(sector: LostSector) -> str:
    return f"{DESTINATION_SHORT_NAMES[sector.destination]} Lost Sector: {sector.name}"


def public_event_location_name(event: PublicEvent) -> str:
    return f"{DESTINATION_SHORT_NAMES[event.destination]} Public Event: {event.name}"


# Milestones: the keys the Sunrise bridge reports, `<script stem>/<name>`. A mission reports
# `complete` from `context:complete_mission{}`; freeroam scripts report the others.
COMPLETE_MILESTONE = "complete"

FREEROAM_SCRIPTS = {destination.name: destination.freeroam for destination in DESTINATIONS}


def activity_milestone(activity: Activity) -> str:
    return f"{activity.script}/{COMPLETE_MILESTONE}"


def lost_sector_milestone(sector: LostSector) -> str:
    return f"{FREEROAM_SCRIPTS[sector.destination]}/lost_sector/{sector.region_index}"


def public_event_milestone(event: PublicEvent) -> str:
    return f"{FREEROAM_SCRIPTS[event.destination]}/public_event/{event.module}"


# Unlock keys the client sends for progression items. Sunrise records them; gating destinations
# and subclasses on them is game-side work still to come.
def destination_unlock_key(destination: str) -> str:
    return "destination." + destination.lower().replace(" ", "_")


def subclass_unlock_key(subclass: str) -> str:
    return "subclass." + subclass.split()[0].lower()


# Items. Grants resolve on the game side: the client maps each item to a Sunrise grant
# (GrantItemOperation for gear, an unlock flag for access and subclasses).
SUBCLASSES = ("Arc Subclass", "Solar Subclass", "Void Subclass")

EXOTIC_WEAPON = "Random Exotic Weapon"
EXOTIC_ARMOR = "Random Exotic Armor"
LEGENDARY_WEAPON = "Random Legendary Weapon"
LEGENDARY_ARMOR = "Random Legendary Armor"
GLIMMER = "Glimmer Cache"

ITEM_IDS: dict[str, int] = {
    **{access_item_name(destination.name): 100 + index for index, destination in enumerate(DESTINATIONS, 1)},
    **{subclass: 200 + index for index, subclass in enumerate(SUBCLASSES, 1)},
    EXOTIC_WEAPON: 301,
    EXOTIC_ARMOR: 302,
    LEGENDARY_WEAPON: 401,
    LEGENDARY_ARMOR: 402,
    GLIMMER: 501,
}
