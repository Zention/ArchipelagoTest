import asyncio
from collections.abc import Sequence

import colorama

from CommonClient import get_base_parser, handle_url_arg


def launch_sunrise_client(*args: Sequence[str]) -> None:
    from .sunrise_client import main

    parser = get_base_parser(description="Links Sunrise to an Archipelago multiworld.")
    parser.add_argument("--name", default=None, help="Slot name to connect as.")
    parser.add_argument("--sunrise-dir", default=None, help="The Sunrise folder: <Destiny 2>/bin/x64/Sunrise.")
    parser.add_argument("url", nargs="?", help="Archipelago connection url")

    launch_args = handle_url_arg(parser.parse_args(args))

    colorama.just_fix_windows_console()
    asyncio.run(main(launch_args))
    colorama.deinit()
