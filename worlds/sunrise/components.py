from worlds.LauncherComponents import Component, Type, components, launch


def run_client(*args: str) -> None:
    from .client.launch import launch_sunrise_client

    launch(launch_sunrise_client, name="Sunrise Client", args=args)


components.append(
    Component(
        "Sunrise Client",
        func=run_client,
        game_name="Sunrise",
        component_type=Type.CLIENT,
        supports_uri=True,
    )
)
