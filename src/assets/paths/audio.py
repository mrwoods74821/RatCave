from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class MenuAudioPaths:
    menu_music: Path
    custom_night_music: Path
    extras_music: Path
    menu_click_sfx: Path
    options_open_sfx: tuple[Path, Path]


def get_audio_paths(project_root: Path) -> MenuAudioPaths:
    sounds_root = project_root / "assets" / "Sounds" / "OST"
    ui_sounds_root = project_root / "assets" / "Sounds" / "UI"
    return MenuAudioPaths(
        menu_music=sounds_root / "Gateway.mp3",
        custom_night_music=sounds_root / "Custom Night.mp3",
        extras_music=sounds_root / "Extras.mp3",
        menu_click_sfx=ui_sounds_root / "mark.wav",
        options_open_sfx=(
            ui_sounds_root / "pageturn1.wav",
            ui_sounds_root / "pageturn2.wav",
        ),
    )
