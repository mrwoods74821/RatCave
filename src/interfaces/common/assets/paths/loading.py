from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class LoadingInterfacePaths:
    warning: Path


def get_loading_paths(interfaces_root: Path) -> LoadingInterfacePaths:
    loading_root = interfaces_root / "Loading"
    return LoadingInterfacePaths(
        warning=loading_root / "warning.png",
    )