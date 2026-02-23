from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class MenuInterfacePaths:
    menu_background: Path
    continue_background: Path
    button_intro: Path
    night_buttons: tuple[Path, ...]
    options_slider: Path


def get_menu_paths(interfaces_root: Path) -> MenuInterfacePaths:
    menus_root = interfaces_root / "Menus"
    options_root = menus_root / "Options"
    return MenuInterfacePaths(
        menu_background=menus_root / "Menu_Blank.png",
        continue_background=menus_root / "Night_Continue.png",
        button_intro=menus_root / "button_intro.png",
        night_buttons=tuple(menus_root / f"button_night{i}.png" for i in range(1, 7)),
        options_slider=options_root / "Slider.png",
    )