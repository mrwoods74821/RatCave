from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AreaDefinition:
    area_id: str
    background_path: Path
    lit_background_path: Path | None = None
    parallax_overscan: float = 1.24


def build_area_registry(project_root: Path) -> dict[str, AreaDefinition]:
    areas_root = project_root / "assets" / "Areas"
    return {
        "main_hall_dark": AreaDefinition(
            area_id="main_hall_dark",
            background_path=areas_root / "Main Hall Dark.png",
            lit_background_path=areas_root / "Main Hall.png",
            parallax_overscan=1.24,
        ),
    }