from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import sdl2

from src.interfaces.common.assets.asset_loader import AssetLoader
from src.scenes.base import BaseScene
from src.systems.areas import AreaBackgroundRenderer, build_area_registry

if TYPE_CHECKING:
    from src.core.scene_manager import SceneManager


class GameplayScene(BaseScene):
    def __init__(self, manager: SceneManager, renderer: int, project_root: Path) -> None:
        super().__init__(manager)
        self.renderer = renderer
        self.project_root = project_root

        self.asset_loader = AssetLoader(self.renderer)
        self.area_registry = build_area_registry(self.project_root)
        self.area_renderer = AreaBackgroundRenderer(
            renderer=self.renderer,
            loader=self.asset_loader,
            width=self.manager.game.width,
            height=self.manager.game.height,
        )

        self._fade_in_elapsed = 0.0
        self._fade_in_duration = 1.6

    def enter(self) -> None:
        self._fade_in_elapsed = 0.0
        self.area_renderer.set_view_size(self.manager.game.width, self.manager.game.height)
        self.area_renderer.set_area(self.area_registry["main_hall_dark"])

    def exit(self) -> None:
        self.asset_loader.destroy_all()

    def handle_event(self, event: sdl2.SDL_Event) -> None:
        if event.type == sdl2.SDL_WINDOWEVENT and event.window.event == sdl2.SDL_WINDOWEVENT_SIZE_CHANGED:
            self.area_renderer.set_view_size(self.manager.game.width, self.manager.game.height)

    def update(self, dt: float) -> None:
        if self._fade_in_elapsed < self._fade_in_duration:
            self._fade_in_elapsed = min(self._fade_in_duration, self._fade_in_elapsed + dt)

    def render(self) -> None:
        self.area_renderer.render()

        fade_t = min(1.0, self._fade_in_elapsed / max(0.001, self._fade_in_duration))
        alpha = int((1.0 - fade_t) * 255)
        if alpha > 0:
            sdl2.SDL_SetRenderDrawBlendMode(self.renderer, sdl2.SDL_BLENDMODE_BLEND)
            sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, alpha)
            rect = sdl2.SDL_Rect(0, 0, self.manager.game.width, self.manager.game.height)
            sdl2.SDL_RenderFillRect(self.renderer, rect)
