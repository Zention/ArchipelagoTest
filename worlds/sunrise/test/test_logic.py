from .. import data
from .bases import SunriseTestBase


class TestDefaults(SunriseTestBase):
    def test_prologue_needs_nothing(self) -> None:
        for name in data.RED_WAR_PROLOGUE:
            self.assertTrue(self.can_reach_location(f"Red War: {name}"))

    def test_destination_needs_subclass(self) -> None:
        # EDZ access is precollected by default; a subclass is still missing.
        self.assertFalse(self.can_reach_location("EDZ Lost Sector: The Drain"))
        self.collect_by_name("Void Subclass")
        self.assertTrue(self.can_reach_location("EDZ Lost Sector: The Drain"))

    def test_story_order(self) -> None:
        self.collect_by_name(["Arc Subclass", "Titan Access", "Io Access"])
        # Sacrilege on Io comes after the Nessus missions.
        self.assertFalse(self.can_reach_location("Red War: Sacrilege"))
        self.collect_by_name("Nessus Access")
        self.assertTrue(self.can_reach_location("Red War: Sacrilege"))

    def test_goal_needs_red_war_destinations(self) -> None:
        self.collect_by_name(["Solar Subclass", "Titan Access", "Nessus Access"])
        self.assertBeatable(False)
        self.collect_by_name("Io Access")
        self.assertBeatable(True)


class TestMinimal(SunriseTestBase):
    """Red War only, no starting destination: the smallest pool still has to fill."""

    options = {
        "starting_destination": "none",
        "include_strikes": False,
        "include_adventures": False,
        "include_lost_sectors": False,
        "exotic_count": 20,
    }

    def test_only_red_war_destinations(self) -> None:
        self.assertEqual(
            sorted(self.world.active_destinations),
            sorted([data.EDZ, data.TITAN, data.NESSUS, data.IO]),
        )

    def test_pool_matches_locations(self) -> None:
        self.assertEqual(len(self.multiworld.get_locations(self.player)) - 1, len(data.RED_WAR))


class TestEverything(SunriseTestBase):
    options = {
        "starting_destination": "random_destination",
        "include_public_events": True,
        "story_order": False,
        "subclasses_required": False,
    }

    def test_all_destinations_active(self) -> None:
        self.assertEqual(len(self.world.active_destinations), len(data.DESTINATIONS))
