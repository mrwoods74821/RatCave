from __future__ import annotations

from dataclasses import dataclass

from src.interfaces.common.assets.asset_loader import AssetLoader, TextureAsset
from src.interfaces.common.assets.asset_paths import InterfaceAssetPaths
from src.interfaces.loading.warning_screen import WarningScreenInterface


@dataclass
class MenuAssets:
    night_button_assets: list[TextureAsset]
    custom_night_assets: list[list[TextureAsset]]
    extras_ricky_frames: list[TextureAsset]
    extras_jolly_frames: list[TextureAsset]
    extras_carry_frames: list[TextureAsset]
    extras_sally_frames: list[TextureAsset]
    extras_layla_frames: list[TextureAsset]


def load_menu_assets(
    renderer: int,
    window_w: int,
    window_h: int,
    loader: AssetLoader,
    paths: InterfaceAssetPaths,
) -> MenuAssets:
    warning_screen = WarningScreenInterface(
        renderer=renderer,
        window_w=window_w,
        window_h=window_h,
        loader=loader,
        warning_path=paths.loading.warning,
    )
    load_steps = [
        ("menu_background", paths.menu.menu_background),
        ("continue_background", paths.menu.continue_background),
        ("button_intro", paths.menu.button_intro),
        ("options_slider", paths.menu.options_slider),
        ("custom_carry_1", paths.custom_night.custom_night_images[0]),
        ("custom_carry_2", paths.custom_night.custom_night_images[1]),
        ("custom_carry_3", paths.custom_night.custom_night_images[2]),
        ("custom_jolly_1", paths.custom_night.custom_night_images[3]),
        ("custom_jolly_2", paths.custom_night.custom_night_images[4]),
        ("custom_jolly_3", paths.custom_night.custom_night_images[5]),
        ("custom_layla_1", paths.custom_night.custom_night_images[6]),
        ("custom_layla_2", paths.custom_night.custom_night_images[7]),
        ("custom_layla_3", paths.custom_night.custom_night_images[8]),
        ("custom_ricky_1", paths.custom_night.custom_night_images[9]),
        ("custom_ricky_2", paths.custom_night.custom_night_images[10]),
        ("custom_ricky_3", paths.custom_night.custom_night_images[11]),
        ("custom_sally_1", paths.custom_night.custom_night_images[12]),
        ("custom_sally_2", paths.custom_night.custom_night_images[13]),
        ("custom_sally_3", paths.custom_night.custom_night_images[14]),
    ]
    load_steps.extend(
        (f"extras_ricky_{index:04d}", path)
        for index, path in enumerate(paths.extras.ricky_frames, start=1)
    )
    load_steps.extend(
        (f"extras_jolly_{index:04d}", path)
        for index, path in enumerate(paths.extras.jolly_frames, start=1)
    )
    load_steps.extend(
        (f"extras_carry_{index:04d}", path)
        for index, path in enumerate(paths.extras.carry_frames, start=1)
    )
    load_steps.extend(
        (f"extras_sally_{index:04d}", path)
        for index, path in enumerate(paths.extras.sally_frames, start=1)
    )
    load_steps.extend(
        (f"extras_layla_{index:04d}", path)
        for index, path in enumerate(paths.extras.layla_frames, start=1)
    )
    warning_screen.show_and_load(
        load_steps=load_steps,
        warning_seconds=10.0,
        fade_in_seconds=1.1,
        fade_out_seconds=1.1,
    )

    night_button_assets = loader.load_textures("button_night", list(paths.menu.night_buttons))
    custom_night_assets = [
        [
            loader.get("custom_carry_1"),
            loader.get("custom_carry_2"),
            loader.get("custom_carry_3"),
        ],
        [
            loader.get("custom_jolly_1"),
            loader.get("custom_jolly_2"),
            loader.get("custom_jolly_3"),
        ],
        [
            loader.get("custom_layla_1"),
            loader.get("custom_layla_2"),
            loader.get("custom_layla_3"),
        ],
        [
            loader.get("custom_ricky_1"),
            loader.get("custom_ricky_2"),
            loader.get("custom_ricky_3"),
        ],
        [
            loader.get("custom_sally_1"),
            loader.get("custom_sally_2"),
            loader.get("custom_sally_3"),
        ],
    ]
    extras_ricky_frames = [
        loader.get(f"extras_ricky_{index:04d}")
        for index in range(1, len(paths.extras.ricky_frames) + 1)
    ]
    extras_jolly_frames = [
        loader.get(f"extras_jolly_{index:04d}")
        for index in range(1, len(paths.extras.jolly_frames) + 1)
    ]
    extras_carry_frames = [
        loader.get(f"extras_carry_{index:04d}")
        for index in range(1, len(paths.extras.carry_frames) + 1)
    ]
    extras_sally_frames = [
        loader.get(f"extras_sally_{index:04d}")
        for index in range(1, len(paths.extras.sally_frames) + 1)
    ]
    extras_layla_frames = [
        loader.get(f"extras_layla_{index:04d}")
        for index in range(1, len(paths.extras.layla_frames) + 1)
    ]
    return MenuAssets(
        night_button_assets=night_button_assets,
        custom_night_assets=custom_night_assets,
        extras_ricky_frames=extras_ricky_frames,
        extras_jolly_frames=extras_jolly_frames,
        extras_carry_frames=extras_carry_frames,
        extras_sally_frames=extras_sally_frames,
        extras_layla_frames=extras_layla_frames,
    )
