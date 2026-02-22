from __future__ import annotations

import time
from pathlib import Path

import sdl2

from src.interfaces.common.assets.asset_loader import AssetLoader
from src.interfaces.common.base_interface import BaseInterface


class WarningScreenInterface(BaseInterface):
    def __init__(self, renderer: int, window_w: int, window_h: int, loader: AssetLoader, warning_path: Path) -> None:
        self.renderer = renderer
        self.window_w = window_w
        self.window_h = window_h
        self.loader = loader
        self.warning_path = warning_path

    def _draw_warning(self, texture: int) -> None:
        sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, 255)
        sdl2.SDL_RenderClear(self.renderer)
        dst = sdl2.SDL_Rect(0, 0, self.window_w, self.window_h)
        sdl2.SDL_RenderCopy(self.renderer, texture, None, dst)

    def _draw_black_overlay(self, alpha: int) -> None:
        alpha = max(0, min(255, alpha))
        if alpha <= 0:
            return
        sdl2.SDL_SetRenderDrawBlendMode(self.renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, alpha)
        rect = sdl2.SDL_Rect(0, 0, self.window_w, self.window_h)
        sdl2.SDL_RenderFillRect(self.renderer, rect)

    def _poll_quit(self, event: sdl2.SDL_Event) -> None:
        while sdl2.SDL_PollEvent(event):
            if event.type == sdl2.SDL_QUIT:
                raise RuntimeError("Quit requested during warning/loading stage.")

    def show_and_load(
        self,
        load_steps: list[tuple[str, Path]],
        warning_seconds: float = 10.0,
        fade_in_seconds: float = 1.1,
        fade_out_seconds: float = 1.1,
    ) -> None:
        warning_asset = self.loader.load_texture("warning_screen", self.warning_path)

        event = sdl2.SDL_Event()
        step_index = 0

        fade_in_start = time.perf_counter()
        while True:
            self._poll_quit(event)

            elapsed = time.perf_counter() - fade_in_start
            t = min(1.0, elapsed / max(0.001, fade_in_seconds))
            alpha = int((1.0 - t) * 255)

            self._draw_warning(warning_asset.texture)
            self._draw_black_overlay(alpha)
            sdl2.SDL_RenderPresent(self.renderer)

            if step_index < len(load_steps):
                key, path = load_steps[step_index]
                self.loader.load_texture(key, path)
                step_index += 1

            if t >= 1.0:
                break

            sdl2.SDL_Delay(10)

        hold_start = time.perf_counter()
        while True:
            self._poll_quit(event)

            elapsed = time.perf_counter() - hold_start
            self._draw_warning(warning_asset.texture)
            sdl2.SDL_RenderPresent(self.renderer)

            if step_index < len(load_steps):
                key, path = load_steps[step_index]
                self.loader.load_texture(key, path)
                step_index += 1

            if elapsed >= warning_seconds:
                break

            sdl2.SDL_Delay(10)

        while step_index < len(load_steps):
            key, path = load_steps[step_index]
            self.loader.load_texture(key, path)
            step_index += 1

        fade_out_start = time.perf_counter()
        while True:
            self._poll_quit(event)

            elapsed = time.perf_counter() - fade_out_start
            t = min(1.0, elapsed / max(0.001, fade_out_seconds))
            alpha = int(t * 255)

            self._draw_warning(warning_asset.texture)
            self._draw_black_overlay(alpha)
            sdl2.SDL_RenderPresent(self.renderer)

            if t >= 1.0:
                break

            sdl2.SDL_Delay(10)