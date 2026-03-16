from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.assets.paths import (
    CustomNightInterfacePaths,
    ExtrasInterfacePaths,
    LoadingInterfacePaths,
    MenuAudioPaths,
    MenuInterfacePaths,
    get_audio_paths,
    get_custom_night_paths,
    get_extras_paths,
    get_loading_paths,
    get_menu_paths,
)


@dataclass(frozen=True)
class InterfaceAssetPaths:
    loading: LoadingInterfacePaths
    menu: MenuInterfacePaths
    custom_night: CustomNightInterfacePaths
    extras: ExtrasInterfacePaths
    audio: MenuAudioPaths


def get_interface_asset_paths(project_root: Path) -> InterfaceAssetPaths:
    interfaces_root = project_root / "assets" / "Interfaces"
    return InterfaceAssetPaths(
        loading=get_loading_paths(interfaces_root),
        menu=get_menu_paths(interfaces_root),
        custom_night=get_custom_night_paths(interfaces_root),
        extras=get_extras_paths(interfaces_root),
        audio=get_audio_paths(project_root),
    )
