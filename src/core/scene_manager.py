from __future__ import annotations

from typing import Dict, Optional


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


class SceneManager:
    def __init__(self) -> None:
        self._scenes: Dict[str, BaseScene] = {}
        self._current: Optional[BaseScene] = None
        self._current_name: Optional[str] = None

    @property
    def current_name(self) -> Optional[str]:
        return self._current_name

    def register(self, name: str, scene: BaseScene) -> None:
        self._scenes[name] = scene

    def change(self, name: str) -> None:
        if name not in self._scenes:
            raise ValueError(f"Scene not registered: {name}")

        if self._current is not None:
            self._current.exit()

        self._current = self._scenes[name]
        self._current_name = name
        self._current.enter()

    def handle_event(self, event: any) -> None:
        if self._current is not None:
            self._current.handle_event(event)

    def update(self, dt: float) -> None:
        if self._current is not None:
            self._current.update(dt)

    def render(self) -> None:
        if self._current is not None:
            self._current.render()