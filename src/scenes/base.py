from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.core.scene_manager import SceneManager


class BaseScene:
    def __init__(self, manager: SceneManager) -> None:
        self.manager = manager

    def enter(self) -> None:
        pass

    def exit(self) -> None:
        pass

    def handle_event(self, event: any) -> None:
        pass

    def update(self, dt: float) -> None:
        pass

    def render(self) -> None:
        pass