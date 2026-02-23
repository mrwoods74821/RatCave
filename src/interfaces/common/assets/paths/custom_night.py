from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CustomNightInterfacePaths:
    custom_night_video: Path
    custom_night_images: tuple[Path, ...]


def get_custom_night_paths(interfaces_root: Path) -> CustomNightInterfacePaths:
    custom_night_root = interfaces_root / "Custom Night"
    return CustomNightInterfacePaths(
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