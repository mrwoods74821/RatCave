from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class InterfaceAssetPaths:
    warning: Path
    menu_background: Path
    menu_dust: Path


def get_interface_asset_paths(project_root: Path) -> InterfaceAssetPaths:
    interfaces_root = project_root / "assets" / "Interfaces"
    loading_root = interfaces_root / "Loading"
    menus_root = interfaces_root / "Menus"

    return InterfaceAssetPaths(
        warning=loading_root / "warning.png",
        menu_background=menus_root / "Menu.png",
        menu_dust=menus_root / "dust.png",
    )
