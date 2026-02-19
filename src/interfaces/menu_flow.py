from __future__ import annotations

import time
from pathlib import Path

import sdl2

from src.interfaces.asset_loader import AssetLoader
from src.interfaces.asset_paths import get_interface_asset_paths
from src.interfaces.menu_screen import MainMenuInterface
from src.interfaces.warning_screen import WarningScreenInterface


class MainMenuFlow:
    def __init__(self, renderer: int, window_w: int, window_h: int, project_root: Path) -> None:
        self.renderer = renderer
        self.window_w = window_w
        self.window_h = window_h
        self.project_root = project_root

    def run(self) -> None:
        paths = get_interface_asset_paths(self.project_root)
        asset_loader = AssetLoader(self.renderer)

        try:
            warning_screen = WarningScreenInterface(
                renderer=self.renderer,
                window_w=self.window_w,
                window_h=self.window_h,
                loader=asset_loader,
                warning_path=paths.warning,
            )
            warning_screen.show_and_load(
                load_steps=[
                    ("menu_background", paths.menu_background),
                ],
                warning_seconds=10.0,
                fade_in_seconds=1.1,
                fade_out_seconds=1.1,
            )

            menu_background = asset_loader.get("menu_background")
            menu_interface = MainMenuInterface(
                width=self.window_w,
                height=self.window_h,
                bg_asset=menu_background,
            )

            event = sdl2.SDL_Event()

            black_hold_seconds = 2.0
            black_hold_start = time.perf_counter()
            while True:
                while sdl2.SDL_PollEvent(event):
                    if event.type == sdl2.SDL_QUIT:
                        return

                elapsed_hold = time.perf_counter() - black_hold_start
                sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, 255)
                sdl2.SDL_RenderClear(self.renderer)
                sdl2.SDL_RenderPresent(self.renderer)

                if elapsed_hold >= black_hold_seconds:
                    break

                sdl2.SDL_Delay(10)

            running = True
            last_time = time.perf_counter()
            menu_intro_elapsed = 0.0
            menu_fade_in_seconds = 2.4

            while running:
                now = time.perf_counter()
                dt = min(now - last_time, 0.05)
                last_time = now
                menu_intro_elapsed += dt

                while sdl2.SDL_PollEvent(event):
                    if event.type == sdl2.SDL_QUIT:
                        running = False

                menu_interface.update(dt)
                menu_interface.render(self.renderer)

                fade_t = min(1.0, menu_intro_elapsed / max(0.001, menu_fade_in_seconds))
                fade_alpha = int((1.0 - fade_t) * 255)
                if fade_alpha > 0:
                    sdl2.SDL_SetRenderDrawBlendMode(self.renderer, sdl2.SDL_BLENDMODE_BLEND)
                    sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, fade_alpha)
                    rect = sdl2.SDL_Rect(0, 0, self.window_w, self.window_h)
                    sdl2.SDL_RenderFillRect(self.renderer, rect)

                sdl2.SDL_RenderPresent(self.renderer)
                sdl2.SDL_Delay(16)
        finally:
            asset_loader.destroy_all()