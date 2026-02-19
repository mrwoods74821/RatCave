from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class InterfaceAssetPaths:
    warning: Path
    menu_background: Path
    menu_music: Path
    menu_click_sfx: Path
    options_open_sfx: tuple[Path, Path]
    options_toggle_frames: tuple[Path, ...]


def get_interface_asset_paths(project_root: Path) -> InterfaceAssetPaths:
    interfaces_root = project_root / "assets" / "Interfaces"
    loading_root = interfaces_root / "Loading"
    menus_root = interfaces_root / "Menus"
    sounds_root = project_root / "assets" / "Sounds" / "OST"
    ui_sounds_root = project_root / "assets" / "Sounds" / "UI"

    options_root = menus_root / "Options"

    return InterfaceAssetPaths(
        warning=loading_root / "warning.png",
        menu_background=menus_root / "Menu_Blank.png",
        menu_music=sounds_root / "Gateway.mp3",
        menu_click_sfx=ui_sounds_root / "mark.wav",
        options_open_sfx=(
            ui_sounds_root / "pageturn1.wav",
            ui_sounds_root / "pageturn2.wav",
        ),
        options_toggle_frames=tuple(options_root / f"opt_button{i}.png" for i in range(1, 19)),
    )