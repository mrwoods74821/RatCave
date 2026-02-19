from __future__ import annotations

import ctypes
import random
import time
from pathlib import Path

import sdl2
import sdl2.sdlmixer as sdlmixer

from src.interfaces.common.asset_loader import AssetLoader
from src.interfaces.common.asset_paths import get_interface_asset_paths
from src.interfaces.loading.warning_screen import WarningScreenInterface
from src.interfaces.main_menu.screen import MainMenuInterface


class MainMenuFlow:
    def __init__(
        self,
        renderer: int,
        window: int,
        window_w: int,
        window_h: int,
        project_root: Path,
    ) -> None:
        self.renderer = renderer
        self.window = window
        self.window_w = window_w
        self.window_h = window_h
        self.project_root = project_root

    def _get_display_size(self) -> tuple[int, int]:
        display_mode = sdl2.SDL_DisplayMode()
        if sdl2.SDL_GetCurrentDisplayMode(0, ctypes.byref(display_mode)) != 0:
            return max(1, self.window_w), max(1, self.window_h)
        return max(1, int(display_mode.w)), max(1, int(display_mode.h))

    def _get_window_size(self) -> tuple[int, int]:
        w = ctypes.c_int(0)
        h = ctypes.c_int(0)
        sdl2.SDL_GetWindowSize(self.window, ctypes.byref(w), ctypes.byref(h))
        return max(1, w.value), max(1, h.value)

    def _apply_windowed_full_coverage(self) -> tuple[int, int]:
        from src.core.constants import SCREEN_HEIGHT, SCREEN_WIDTH

        sdl2.SDL_SetWindowFullscreen(self.window, 0)
        sdl2.SDL_SetWindowBordered(self.window, sdl2.SDL_TRUE)
        sdl2.SDL_SetWindowSize(self.window, SCREEN_WIDTH, SCREEN_HEIGHT)
        sdl2.SDL_SetWindowPosition(
            self.window, sdl2.SDL_WINDOWPOS_CENTERED, sdl2.SDL_WINDOWPOS_CENTERED
        )
        return self._get_window_size()

    def _apply_fullscreen(self) -> tuple[int, int]:
        if sdl2.SDL_SetWindowFullscreen(self.window, sdl2.SDL_WINDOW_FULLSCREEN_DESKTOP) != 0:
            raise RuntimeError("Failed to enable fullscreen desktop mode.")
        return self._get_window_size()

    def _set_master_volume(self, normalized_volume: float) -> None:
        normalized_volume = max(0.0, min(1.0, normalized_volume))
        sdl_volume = int(round(normalized_volume * sdlmixer.MIX_MAX_VOLUME))
        sdlmixer.Mix_VolumeMusic(sdl_volume)
        sdlmixer.Mix_Volume(-1, sdl_volume)

    def run(self) -> None:
        paths = get_interface_asset_paths(self.project_root)
        asset_loader = AssetLoader(self.renderer)
        menu_music = None
        menu_click_sfx = None
        options_open_sfx_chunks: list[int] = []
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
                ],
                warning_seconds=10.0,
                fade_in_seconds=1.1,
                fade_out_seconds=1.1,
            )

            menu_background = asset_loader.get("menu_background")

            option_toggle_assets = []
            for idx, frame_path in enumerate(paths.options_toggle_frames, start=1):
                if not frame_path.exists():
                    raise FileNotFoundError(f"Options toggle frame not found: {frame_path}")
                option_toggle_assets.append(asset_loader.load_texture(f"options_toggle_{idx}", frame_path))

            menu_interface = MainMenuInterface(
                width=self.window_w,
                height=self.window_h,
                bg_asset=menu_background,
                options_toggle_frames=option_toggle_assets,
                initial_volume=0.7,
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
            if not paths.menu_click_sfx.exists():
                raise FileNotFoundError(f"Menu click sound not found: {paths.menu_click_sfx}")
            for open_sfx_path in paths.options_open_sfx:
                if not open_sfx_path.exists():
                    raise FileNotFoundError(f"Options open sound not found: {open_sfx_path}")

            menu_music = sdlmixer.Mix_LoadMUS(str(paths.menu_music).encode("utf-8"))
            if not menu_music:
                raise RuntimeError(f"Failed to load menu music: {paths.menu_music}")

            menu_click_sfx = sdlmixer.Mix_LoadWAV(str(paths.menu_click_sfx).encode("utf-8"))
            if not menu_click_sfx:
                raise RuntimeError(f"Failed to load menu click sound: {paths.menu_click_sfx}")

            for open_sfx_path in paths.options_open_sfx:
                chunk = sdlmixer.Mix_LoadWAV(str(open_sfx_path).encode("utf-8"))
                if chunk:
                    options_open_sfx_chunks.append(chunk)

            self._set_master_volume(0.7)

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
                    elif event.type == sdl2.SDL_MOUSEBUTTONDOWN and event.button.button == sdl2.SDL_BUTTON_LEFT:
                        action = menu_interface.handle_mouse_down(event.button.x, event.button.y) if menu_interface else None
                        if action:
                            action_type = action.get("type")
                            if menu_click_sfx and action_type != "volume_changed":
                                sdlmixer.Mix_PlayChannel(-1, menu_click_sfx, 0)
                            if action_type in ("open_options", "back_to_main") and options_open_sfx_chunks:
                                sdlmixer.Mix_PlayChannel(-1, random.choice(options_open_sfx_chunks), 0)

                        if action and action.get("type") == "toggle_fullscreen":
                            enabled = bool(action.get("enabled"))
                            if enabled:
                                self.window_w, self.window_h = self._apply_fullscreen()
                            else:
                                self.window_w, self.window_h = self._apply_windowed_full_coverage()
                            menu_interface.set_view_size(self.window_w, self.window_h)
                        elif action and action.get("type") == "volume_changed":
                            self._set_master_volume(float(action.get("volume", 0.7)))
                    elif event.type == sdl2.SDL_MOUSEMOTION:
                        action = menu_interface.handle_mouse_motion(event.motion.x, event.motion.y) if menu_interface else None
                        if action and action.get("type") == "volume_changed":
                            self._set_master_volume(float(action.get("volume", 0.7)))
                    elif event.type == sdl2.SDL_MOUSEBUTTONUP and event.button.button == sdl2.SDL_BUTTON_LEFT:
                        if menu_interface:
                            menu_interface.handle_mouse_up(event.button.x, event.button.y)

                if menu_interface:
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
            if menu_click_sfx:
                sdlmixer.Mix_FreeChunk(menu_click_sfx)
            for options_open_chunk in options_open_sfx_chunks:
                sdlmixer.Mix_FreeChunk(options_open_chunk)
            if menu_interface:
                menu_interface.shutdown()
            asset_loader.destroy_all()