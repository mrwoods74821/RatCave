from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ExtrasInterfacePaths:
    extras_menu_video: Path
    ricky_frames: tuple[Path, ...]
    jolly_frames: tuple[Path, ...]
    carry_frames: tuple[Path, ...]
    sally_frames: tuple[Path, ...]
    layla_frames: tuple[Path, ...]
    jumpscare_videos: tuple[Path, ...]


def get_extras_paths(interfaces_root: Path) -> ExtrasInterfacePaths:
    extras_root = interfaces_root / "Extras"
    assets_root = interfaces_root.parent
    ricky_root = assets_root / "Characters" / "Ricky"
    jolly_root = assets_root / "Characters" / "Jolly"
    carry_root = assets_root / "Characters" / "Carry"
    sally_root = assets_root / "Characters" / "Sally"
    layla_root = assets_root / "Characters" / "Layla"
    jumpscares_root = assets_root / "Characters" / "Jumpscares"

    ricky_frames = tuple(ricky_root / f"{index:04d}.png" for index in range(1, 101))
    jolly_frames = tuple(jolly_root / f"{index:04d}.png" for index in range(1, 101))
    carry_frames = tuple(carry_root / f"{index:04d}.png" for index in range(1, 101))
    sally_frames = tuple(sally_root / f"{index:04d}.png" for index in range(1, 101))
    layla_frames = tuple(layla_root / f"area 4 dinning area.png{index:04d}.png" for index in range(1, 101))
    jumpscare_videos = (
        jumpscares_root / "Ricky.mp4",
        jumpscares_root / "Jolly.mp4",
        jumpscares_root / "Carry.mp4",
        jumpscares_root / "Layla.mp4",
        jumpscares_root / "Mascot.mp4",
    )

    return ExtrasInterfacePaths(
        extras_menu_video=extras_root / "ExtrasMenu.mp4",
        ricky_frames=ricky_frames,
        jolly_frames=jolly_frames,
        carry_frames=carry_frames,
        sally_frames=sally_frames,
        layla_frames=layla_frames,
        jumpscare_videos=jumpscare_videos,
    )
