from __future__ import annotations

import time
from pathlib import Path

import sdl2
import sdl2.sdlmixer as sdlmixer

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
        menu_music = None
        menu_interface = None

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
                    ("menu_button_hover", paths.menu_button_hover),
                ],
                warning_seconds=10.0,
                fade_in_seconds=1.1,
                fade_out_seconds=1.1,
            )

            menu_background = asset_loader.get("menu_background")
            menu_button_hover = asset_loader.get("menu_button_hover")
            menu_interface = MainMenuInterface(
                width=self.window_w,
                height=self.window_h,
                bg_asset=menu_background,
                button_hover_asset=menu_button_hover,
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

            if not paths.menu_music.exists():
                raise FileNotFoundError(f"Menu music not found: {paths.menu_music}")

            menu_music = sdlmixer.Mix_LoadMUS(str(paths.menu_music).encode("utf-8"))
            if not menu_music:
                raise RuntimeError(f"Failed to load menu music: {paths.menu_music}")

            running = True
            music_started = False
            last_time = time.perf_counter()
            menu_intro_elapsed = 0.0
            menu_fade_in_seconds = 2.4
            music_start_early_seconds = 0.5
            music_start_time = max(0.0, menu_fade_in_seconds - music_start_early_seconds)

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
                if menu_intro_elapsed >= music_start_time and not music_started:
                    if sdlmixer.Mix_PlayMusic(menu_music, -1) != 0:
                        raise RuntimeError("Failed to start looping menu music.")
                    music_started = True

                fade_alpha = int((1.0 - fade_t) * 255)
                if fade_alpha > 0:
                    sdl2.SDL_SetRenderDrawBlendMode(self.renderer, sdl2.SDL_BLENDMODE_BLEND)
                    sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, fade_alpha)
                    rect = sdl2.SDL_Rect(0, 0, self.window_w, self.window_h)
                    sdl2.SDL_RenderFillRect(self.renderer, rect)

                sdl2.SDL_RenderPresent(self.renderer)
                sdl2.SDL_Delay(16)
        finally:
            sdlmixer.Mix_HaltMusic()
            if menu_music:
                sdlmixer.Mix_FreeMusic(menu_music)
            if menu_interface:
                menu_interface.shutdown()
            asset_loader.destroy_all()
