from __future__ import annotations

from pathlib import Path

import sdl2
import sdl2.sdlimage as sdlimage
import sdl2.sdlmixer as sdlmixer
import sdl2.sdlttf as sdlttf

from src.core.constants import SCREEN_HEIGHT, SCREEN_WIDTH, WINDOW_TITLE
from src.interfaces.main_menu.flow import MainMenuFlow


class Game:
    def __init__(self) -> None:
        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT
        self.title = WINDOW_TITLE.encode("utf-8")

    def run(self) -> None:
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

        window = None
        renderer = None
        try:
            # Initial state: Windowed 1280x720 centered
            self.width = SCREEN_WIDTH
            self.height = SCREEN_HEIGHT

            window = sdl2.SDL_CreateWindow(
                self.title,
                sdl2.SDL_WINDOWPOS_CENTERED,
                sdl2.SDL_WINDOWPOS_CENTERED,
                self.width,
                self.height,
                sdl2.SDL_WINDOW_SHOWN,
            )
            if not window:
                raise RuntimeError("Failed to create SDL window.")

            # Ensure bordered for windowed mode
            sdl2.SDL_SetWindowBordered(window, sdl2.SDL_TRUE)

            renderer = sdl2.SDL_CreateRenderer(window, -1, sdl2.SDL_RENDERER_ACCELERATED)
            if not renderer:
                raise RuntimeError("Failed to create SDL renderer.")

            project_root = Path(__file__).resolve().parents[2]
            menu_flow = MainMenuFlow(
                renderer=renderer,
                window=window,
                window_w=self.width,
                window_h=self.height,
                project_root=project_root,
            )
            menu_flow.run()
        finally:
            if renderer:
                sdl2.SDL_DestroyRenderer(renderer)
            if window:
                sdl2.SDL_DestroyWindow(window)
            sdlmixer.Mix_CloseAudio()
            sdlmixer.Mix_Quit()
            sdlttf.TTF_Quit()
            sdlimage.IMG_Quit()
            sdl2.SDL_Quit()
