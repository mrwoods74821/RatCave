from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class InterfaceAssetPaths:
    warning: Path
    menu_background: Path
    menu_button_hover: Path
    menu_music: Path


def get_interface_asset_paths(project_root: Path) -> InterfaceAssetPaths:
    interfaces_root = project_root / "assets" / "Interfaces"
    loading_root = interfaces_root / "Loading"
    menus_root = interfaces_root / "Menus"
    sounds_root = project_root / "assets" / "Sounds" / "OST"

    return InterfaceAssetPaths(
        warning=loading_root / "warning.png",
        menu_background=menus_root / "Menu.png",
        menu_button_hover=menus_root / "button_hover.png",
        menu_music=sounds_root / "Gateway.mp3",
    )
