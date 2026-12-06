import json
import tempfile
import unittest
from pathlib import Path

from .. import data
from ..client import bridge
from ..locations import LOCATION_NAME_TO_ID


class TestMilestones(unittest.TestCase):
    def test_every_location_has_one_milestone(self) -> None:
        self.assertEqual(sorted(bridge.MILESTONE_LOCATIONS.values()), sorted(LOCATION_NAME_TO_ID.values()))

    def test_keys_match_what_sunrise_reports(self) -> None:
        # Shapes the game side writes: a mission's completion, a Lost Sector region, an event family.
        self.assertEqual(bridge.MILESTONE_LOCATIONS["mission_rise/complete"], 1003)
        self.assertEqual(bridge.MILESTONE_LOCATIONS["edz_freeroam/lost_sector/32"], 4001)
        self.assertEqual(bridge.MILESTONE_LOCATIONS["edz_freeroam/public_event/cabal_excavation"], 5001)
        self.assertEqual(bridge.GOAL_MILESTONE, "mission_reunion/complete")

    def test_unknown_milestones_are_ignored(self) -> None:
        self.assertEqual(bridge.locations_for(["mission_rise/complete", "mission_rise/other"]), {1003})


class TestActions(unittest.TestCase):
    gear = bridge.GearPools({"exotic_weapons": [11, 22, 33]}, glimmer_hash=0)

    def test_progression_items_unlock(self) -> None:
        edz = data.ITEM_IDS["European Dead Zone Access"]
        self.assertEqual(
            bridge.action_for(edz, "s", 0, self.gear),
            {"action": "unlock", "key": "destination.european_dead_zone", "name": "European Dead Zone Access"},
        )
        arc = bridge.action_for(data.ITEM_IDS["Arc Subclass"], "s", 0, self.gear)
        self.assertEqual(arc["key"], "subclass.arc")

    def test_gear_draw_is_stable(self) -> None:
        exotic = data.ITEM_IDS[data.EXOTIC_WEAPON]
        first = bridge.action_for(exotic, "seed:0:1", 4, self.gear)
        self.assertEqual(first["action"], "grant_item")
        self.assertIn(first["item_hash"], (11, 22, 33))
        self.assertEqual(first, bridge.action_for(exotic, "seed:0:1", 4, self.gear))

    def test_empty_pool_grants_nothing(self) -> None:
        armor = bridge.action_for(data.ITEM_IDS[data.EXOTIC_ARMOR], "s", 0, self.gear)
        self.assertEqual(armor["action"], "none")
        glimmer = bridge.action_for(data.ITEM_IDS[data.GLIMMER], "s", 0, self.gear)
        self.assertEqual(glimmer["action"], "none")


class TestFiles(unittest.TestCase):
    def test_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as root:
            directory = bridge.bridge_directory(root)
            self.assertEqual(bridge.read_game_report(directory), bridge.GameReport())

            gear = bridge.read_gear(directory)
            self.assertTrue((directory / bridge.GEAR_FILE).exists())
            self.assertEqual(gear.pools["exotic_weapons"], [])

            document = bridge.client_document("seed:0:1", [data.ITEM_IDS["Io Access"]], gear)
            bridge.write_json_atomically(directory / bridge.CLIENT_FILE, document)
            written = json.loads((directory / bridge.CLIENT_FILE).read_text())
            self.assertEqual(written["protocol"], bridge.PROTOCOL)
            self.assertEqual(written["items"][0]["key"], "destination.io")

            # The shape Sunrise writes (see archipelago_protocol.cpp).
            (directory / bridge.GAME_FILE).write_text(
                '{"protocol": 1, "seed": "seed:0:1", "applied": 1, "status": "ready",'
                ' "milestones": ["mission_towerfall/complete"], "unlocks": ["destination.io"],'
                ' "failures": [{"index": 0, "reason": "item_definition"}]}'
            )
            report = bridge.read_game_report(directory)
            self.assertEqual(report.applied, 1)
            self.assertEqual(bridge.locations_for(report.milestones), {1001})
            self.assertEqual(report.failures[0]["reason"], "item_definition")

    def test_bad_gear_file_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            bridge.GearPools.from_json({"exotic_weapons": ["not a hash"]})


class TestClientImports(unittest.TestCase):
    def test_client_module_loads(self) -> None:
        from ..client import sunrise_client

        self.assertEqual(sunrise_client.SunriseContext.game, "Sunrise")
