from test.bases import WorldTestBase

from ..world import SunriseWorld


class SunriseTestBase(WorldTestBase):
    game = "Sunrise"
    world: SunriseWorld
