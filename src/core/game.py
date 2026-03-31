from __future__ import annotations

import time
from pathlib import Path

import sdl2
import sdl2.sdlimage as sdlimage
import sdl2.sdlmixer as sdlmixer
import sdl2.sdlttf as sdlttf

from src.core.constants import SCREEN_HEIGHT, SCREEN_WIDTH, WINDOW_TITLE
from src.core.scene_manager import SceneManager
from src.scenes.gameplay_scene import GameplayScene
from src.scenes.loading_scene import LoadingScene
from src.scenes.menu_scene import MenuScene
from src.systems.audio_manager import AudioManager


class Game:
    def __init__(self) -> None:
        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT
        self.title = WINDOW_TITLE.encode("utf-8")
        self.running = False
        self.window = None
        self.renderer = None
        self.fullscreen_enabled = True

        self.scene_manager = SceneManager()
        self.scene_manager.game = self  # Give manager a reference to game
        self.audio = AudioManager()
        
        self.project_root = Path(__file__).resolve().parents[2]

    def _init_sdl(self) -> None:
        if sdl2.SDL_Init(sdl2.SDL_INIT_VIDEO | sdl2.SDL_INIT_AUDIO) != 0:
            raise RuntimeError("SDL init failed (video/audio).")

        if sdlimage.IMG_Init(sdlimage.IMG_INIT_PNG) == 0:
            raise RuntimeError("SDL_image PNG init failed.")

        mix_flags = sdlmixer.MIX_INIT_MP3
        if (sdlmixer.Mix_Init(mix_flags) & mix_flags) != mix_flags:
            raise RuntimeError("SDL_mixer MP3 init failed.")

        if sdlmixer.Mix_OpenAudio(44100, sdlmixer.MIX_DEFAULT_FORMAT, 2, 1024) != 0:
            raise RuntimeError("SDL_mixer open audio failed.")

        if sdlttf.TTF_Init() != 0:
            raise RuntimeError("SDL_ttf init failed.")

    def _create_window(self) -> None:
        self.window = sdl2.SDL_CreateWindow(
            self.title,
            sdl2.SDL_WINDOWPOS_CENTERED,
            sdl2.SDL_WINDOWPOS_CENTERED,
            self.width,
            self.height,
            sdl2.SDL_WINDOW_SHOWN,
        )
        if not self.window:
            raise RuntimeError("Failed to create SDL window.")

        sdl2.SDL_SetWindowBordered(self.window, sdl2.SDL_TRUE)
        if self.fullscreen_enabled:
            self.apply_fullscreen()

        self.renderer = sdl2.SDL_CreateRenderer(self.window, -1, sdl2.SDL_RENDERER_ACCELERATED)
        if not self.renderer:
            raise RuntimeError("Failed to create SDL renderer.")

    def apply_fullscreen(self) -> None:
        self.fullscreen_enabled = True
        if sdl2.SDL_SetWindowFullscreen(self.window, sdl2.SDL_WINDOW_FULLSCREEN_DESKTOP) == 0:
            import ctypes
            w = ctypes.c_int(0)
            h = ctypes.c_int(0)
            sdl2.SDL_GetWindowSize(self.window, ctypes.byref(w), ctypes.byref(h))
            self.width = max(1, w.value)
            self.height = max(1, h.value)

    def apply_windowed(self) -> None:
        self.fullscreen_enabled = False
        sdl2.SDL_SetWindowFullscreen(self.window, 0)
        sdl2.SDL_SetWindowBordered(self.window, sdl2.SDL_TRUE)
        sdl2.SDL_SetWindowSize(self.window, SCREEN_WIDTH, SCREEN_HEIGHT)
        sdl2.SDL_SetWindowPosition(self.window, sdl2.SDL_WINDOWPOS_CENTERED, sdl2.SDL_WINDOWPOS_CENTERED)
        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT

    def stop(self) -> None:
        self.running = False

    def run(self) -> None:
        self._init_sdl()
        self._create_window()

        try:
            # Register and set initial scene
            self.scene_manager.register("menu", MenuScene(
                self.scene_manager, self.renderer, self.window, self.project_root
            ))
            self.scene_manager.register("loading", LoadingScene(
                self.scene_manager, self.renderer, self.window, self.project_root
            ))
            self.scene_manager.register("gameplay", GameplayScene(
                self.scene_manager, self.renderer, self.project_root
            ))
            self.scene_manager.change("menu")

            self.running = True
            last_time = time.perf_counter()
            event = sdl2.SDL_Event()

            while self.running:
                now = time.perf_counter()
                dt = min(now - last_time, 0.05)
                last_time = now

                while sdl2.SDL_PollEvent(event):
                    if event.type == sdl2.SDL_QUIT:
                        self.running = False
                    else:
                        self.scene_manager.handle_event(event)

                self.scene_manager.update(dt)

                if self.scene_manager.current_name == "loading":
                    loading_scene = self.scene_manager.get_scene("loading")
                    if isinstance(loading_scene, LoadingScene) and loading_scene.is_ready_for_gameplay():
                        self.scene_manager.change("gameplay")

                sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, 255)
                sdl2.SDL_RenderClear(self.renderer)
                
                self.scene_manager.render()
                
                sdl2.SDL_RenderPresent(self.renderer)
                sdl2.SDL_Delay(16)

        finally:
            self.audio.cleanup()
            if self.renderer:
                sdl2.SDL_DestroyRenderer(self.renderer)
            if self.window:
                sdl2.SDL_DestroyWindow(self.window)
            sdlmixer.Mix_CloseAudio()
            sdlmixer.Mix_Quit()
            sdlttf.TTF_Quit()
            sdlimage.IMG_Quit()
            sdl2.SDL_Quit()
