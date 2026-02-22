from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class InterfaceAssetPaths:
    warning: Path
    menu_background: Path
    continue_background: Path
    button_intro: Path
    night_buttons: tuple[Path, ...]
    menu_music: Path
    custom_night_music: Path
    menu_click_sfx: Path
    options_open_sfx: tuple[Path, Path]
    options_toggle_frames: tuple[Path, ...]
    custom_night_video: Path
    custom_night_images: tuple[Path, ...]


def get_interface_asset_paths(project_root: Path) -> InterfaceAssetPaths:
    interfaces_root = project_root / "assets" / "Interfaces"
    loading_root = interfaces_root / "Loading"
    menus_root = interfaces_root / "Menus"
    sounds_root = project_root / "assets" / "Sounds" / "OST"
    ui_sounds_root = project_root / "assets" / "Sounds" / "UI"

    options_root = menus_root / "Options"
    custom_night_root = interfaces_root / "Custom Night"

    return InterfaceAssetPaths(
        warning=loading_root / "warning.png",
        menu_background=menus_root / "Menu_Blank.png",
        continue_background=menus_root / "Night_Continue.png",
        button_intro=menus_root / "button_intro.png",
        night_buttons=tuple(menus_root / f"button_night{i}.png" for i in range(1, 7)),
        menu_music=sounds_root / "Gateway.mp3",
        custom_night_music=sounds_root / "Custom Night.mp3",
        menu_click_sfx=ui_sounds_root / "mark.wav",
        options_open_sfx=(
            ui_sounds_root / "pageturn1.wav",
            ui_sounds_root / "pageturn2.wav",
        ),
        options_toggle_frames=tuple(options_root / f"opt_button{i}.png" for i in range(1, 19)),
        custom_night_video=custom_night_root / "CustomNight.mp4",
        custom_night_images=(
            custom_night_root / "Carry" / "carry 1.png",
            custom_night_root / "Carry" / "carry 2.png",
            custom_night_root / "Carry" / "carry 3.png",
            custom_night_root / "Jolly" / "jolly 1.png",
            custom_night_root / "Jolly" / "jolly 2.png",
            custom_night_root / "Jolly" / "jolly 3.png",
            custom_night_root / "Layla" / "layla 1.png",
            custom_night_root / "Layla" / "layla 2.png",
            custom_night_root / "Layla" / "layla 3.png",
            custom_night_root / "Ricky" / "ricky 1.png",
            custom_night_root / "Ricky" / "ricky 2.png",
            custom_night_root / "Ricky" / "ricky 3.png",
            custom_night_root / "Sally" / "sally 1.png",
            custom_night_root / "Sally" / "sally 2.png",
            custom_night_root / "Sally" / "sally 3.png",
        ),
    )