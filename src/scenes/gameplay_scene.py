from __future__ import annotations

import ctypes
from pathlib import Path
from typing import TYPE_CHECKING

import sdl2

from src.interfaces.common.assets.asset_loader import AssetLoader
from src.scenes.base import BaseScene
from src.systems.areas import AreaBackgroundRenderer, build_area_registry
from src.systems.flashlight import FlashlightController, FlashlightRenderer
from src.systems.look import MouseParallaxController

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
        self.parallax_controller = MouseParallaxController()
        self._current_area = self.area_registry["main_hall_dark"]

        self.flashlight_controller = FlashlightController()
        self.flashlight_renderer = FlashlightRenderer(
            renderer=self.renderer,
            width=self.manager.game.width,
            height=self.manager.game.height,
        )

        self._beam_path = self.project_root / "assets" / "Interfaces" / "Inventory" / "beam.png"
        self._flashlight_path = self.project_root / "assets" / "Interfaces" / "Inventory" / "flashlight.png"
        self._mouse_x = self.manager.game.width // 2
        self._mouse_y = self.manager.game.height // 2

    def enter(self) -> None:
        self._fade_in_elapsed = 0.0
        self.parallax_controller.reset()
        self.area_renderer.set_view_size(self.manager.game.width, self.manager.game.height)
        self.area_renderer.set_area(self._current_area)
        self.area_renderer.set_parallax(0.0, self.parallax_controller.max_offset)

        beam_asset = self.asset_loader.load_texture("gameplay_flashlight_beam", self._beam_path)
        flashlight_asset = self.asset_loader.load_texture("gameplay_flashlight_icon", self._flashlight_path)
        self.flashlight_renderer.set_assets(beam_asset, flashlight_asset)
        self.flashlight_renderer.set_view_size(self.manager.game.width, self.manager.game.height)

    def exit(self) -> None:
        self.flashlight_renderer.shutdown()
        self.asset_loader.destroy_all()

    def handle_event(self, event: sdl2.SDL_Event) -> None:
        if event.type == sdl2.SDL_WINDOWEVENT and event.window.event == sdl2.SDL_WINDOWEVENT_SIZE_CHANGED:
            self.area_renderer.set_view_size(self.manager.game.width, self.manager.game.height)
            self.flashlight_renderer.set_view_size(self.manager.game.width, self.manager.game.height)

    def update(self, dt: float) -> None:
        mouse_x = ctypes.c_int(0)
        mouse_y = ctypes.c_int(0)
        sdl2.SDL_GetMouseState(ctypes.byref(mouse_x), ctypes.byref(mouse_y))
        self._mouse_x = mouse_x.value
        self._mouse_y = mouse_y.value

        x_offset = self.parallax_controller.update(dt, mouse_x.value, self.manager.game.width)
        self.area_renderer.set_parallax(x_offset, self.parallax_controller.max_offset)

        self.flashlight_renderer.update(dt, self._mouse_x, self._mouse_y)

        anchor_x = self.flashlight_renderer.width // 2
        anchor_y = int(self.flashlight_renderer._smooth_beam_y)
        self.flashlight_controller.update(self._mouse_x, self._mouse_y, anchor_x, anchor_y)

        if self._fade_in_elapsed < self._fade_in_duration:
            self._fade_in_elapsed = min(self._fade_in_duration, self._fade_in_elapsed + dt)

    def render(self) -> None:
        # 1. Render dark background
        self.area_renderer.render()

        # 2. Render flashlight illumination (lit BG masked to beam cone)
        if self.area_renderer.has_lit and self.area_renderer.lit_asset is not None:
            lit_dst = self.area_renderer.get_draw_rect()
            self.flashlight_renderer.render_illumination(
                self.area_renderer.lit_asset.texture,
                lit_dst,
                self.flashlight_controller.beam_angle_deg,
            )

        # 3. Render beam glow + flashlight icon
        self.flashlight_renderer.render_beam_and_icon(self.flashlight_controller.beam_angle_deg)

        # 4. Fade-in overlay (from scene transition)
        fade_t = min(1.0, self._fade_in_elapsed / max(0.001, self._fade_in_duration))
        alpha = int((1.0 - fade_t) * 255)
        if alpha > 0:
            sdl2.SDL_SetRenderDrawBlendMode(self.renderer, sdl2.SDL_BLENDMODE_BLEND)
            sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, alpha)
            rect = sdl2.SDL_Rect(0, 0, self.manager.game.width, self.manager.game.height)
            sdl2.SDL_RenderFillRect(self.renderer, rect)