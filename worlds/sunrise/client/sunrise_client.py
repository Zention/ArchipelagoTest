from __future__ import annotations

import asyncio
from argparse import Namespace
from pathlib import Path
from typing import Any

from CommonClient import ClientCommandProcessor, CommonContext, logger, server_loop
from NetUtils import ClientStatus
from Utils import gui_enabled

from . import bridge

POLL_SECONDS = 0.5


class SunriseCommandProcessor(ClientCommandProcessor):
    ctx: SunriseContext

    def _cmd_sunrise_dir(self, path: str = "") -> bool:
        """Show or set the Sunrise folder: <Destiny 2>/bin/x64/Sunrise."""
        if path:
            self.ctx.set_sunrise_directory(path)
        self.output(f"Sunrise folder: {self.ctx.sunrise_directory or 'not set'}")
        return True

    def _cmd_sunrise(self) -> bool:
        """Show what Sunrise last reported."""
        report = self.ctx.last_report
        self.output(
            f"status: {report.status or 'no game.json yet'}, items applied: {report.applied}, "
            f"milestones: {len(report.milestones)}, failed items: {len(report.failures)}"
        )
        for failure in report.failures[-5:]:
            self.output(f"  item {failure.get('index')} failed: {failure.get('reason')}")
        return True


class SunriseContext(CommonContext):
    game = "Sunrise"
    items_handling = 0b111  # Sunrise applies every item, including its own and starting items.
    command_processor = SunriseCommandProcessor

    def __init__(self, server_address: str | None, password: str | None, sunrise_directory: str | None) -> None:
        super().__init__(server_address, password)
        self.sunrise_directory: Path | None = None
        self.last_report = bridge.GameReport()
        self.written_items: int = -1
        self.written_seed = ""
        self.gear = bridge.GearPools()
        if sunrise_directory:
            self.set_sunrise_directory(sunrise_directory)

    def set_sunrise_directory(self, path: str) -> None:
        directory = Path(path)
        if not directory.is_dir():
            logger.warning(f"{directory} is not a folder.")
            return
        self.sunrise_directory = directory
        self.written_items = -1
        try:
            self.gear = bridge.read_gear(bridge.bridge_directory(directory))
        except (OSError, ValueError) as error:
            logger.warning(f"gear.json was not read: {error}")

    async def server_auth(self, password_requested: bool = False) -> None:
        if password_requested and not self.password:
            await super().server_auth(password_requested)
        await self.get_username()
        await self.send_connect(game=self.game)

    def on_package(self, cmd: str, args: dict[str, Any]) -> None:
        if cmd == "Connected":
            self.written_items = -1
            if self.sunrise_directory is None:
                logger.info("Set the Sunrise folder with /sunrise_dir <Destiny 2>/bin/x64/Sunrise.")

    @property
    def slot_seed(self) -> str | None:
        if self.server_seed_name is None or self.slot is None:
            return None
        return bridge.slot_seed(self.server_seed_name, self.team or 0, self.slot)

    async def sunrise_loop(self) -> None:
        while not self.exit_event.is_set():
            try:
                await self.sync()
            except Exception as error:  # noqa: BLE001 - one bad pass must not end the loop.
                logger.exception(error)
            await asyncio.sleep(POLL_SECONDS)

    async def sync(self) -> None:
        seed = self.slot_seed
        if self.sunrise_directory is None or seed is None or self.server is None:
            return
        directory = bridge.bridge_directory(self.sunrise_directory)

        if self.written_items != len(self.items_received) or self.written_seed != seed:
            item_ids = [item.item for item in self.items_received]
            bridge.write_json_atomically(
                directory / bridge.CLIENT_FILE, bridge.client_document(seed, item_ids, self.gear)
            )
            self.written_items = len(self.items_received)
            self.written_seed = seed

        report = bridge.read_game_report(directory)
        if report.failures and len(report.failures) != len(self.last_report.failures):
            for failure in report.failures[len(self.last_report.failures) :]:
                logger.warning(f"Sunrise could not apply item {failure.get('index')}: {failure.get('reason')}")
        self.last_report = report
        # Milestones belong to the slot the game state is bound to; an older seed's do not count.
        if report.seed != seed:
            return

        new_locations = bridge.locations_for(report.milestones) & self.missing_locations
        if new_locations:
            await self.check_locations(new_locations)
        if bridge.GOAL_MILESTONE in report.milestones and not self.finished_game:
            await self.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
            self.finished_game = True

    def make_gui(self):
        ui = super().make_gui()
        ui.base_title = "Sunrise Client"
        return ui


async def main(args: Namespace) -> None:
    directory = args.sunrise_dir
    if not directory:
        from ..world import SunriseWorld

        directory = str(SunriseWorld.settings.sunrise_directory or "")
    ctx = SunriseContext(args.connect, args.password, directory or None)
    ctx.auth = args.name
    ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")
    loop = asyncio.create_task(ctx.sunrise_loop(), name="sunrise loop")

    if gui_enabled:
        ctx.run_gui()
    ctx.run_cli()

    await ctx.exit_event.wait()
    loop.cancel()
    await ctx.shutdown()
