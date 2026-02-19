from __future__ import annotations

from pathlib import Path

import sdl2
import sdl2.sdlimage as sdlimage

from src.core.constants import SCREEN_HEIGHT, SCREEN_WIDTH, WINDOW_TITLE
from src.interfaces.menu_flow import MainMenuFlow


class Game:
    def __init__(self) -> None:
        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT
        self.title = WINDOW_TITLE.encode("utf-8")

    def run(self) -> None:
        if sdl2.SDL_Init(sdl2.SDL_INIT_VIDEO) != 0:
            raise RuntimeError("SDL video init failed.")

        if sdlimage.IMG_Init(sdlimage.IMG_INIT_PNG) == 0:
            raise RuntimeError("SDL_image PNG init failed.")

        window = None
        renderer = None
        try:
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

            renderer = sdl2.SDL_CreateRenderer(window, -1, sdl2.SDL_RENDERER_ACCELERATED)
            if not renderer:
                raise RuntimeError("Failed to create SDL renderer.")

            project_root = Path(__file__).resolve().parents[2]
            menu_flow = MainMenuFlow(
                renderer=renderer,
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
            sdlimage.IMG_Quit()
            sdl2.SDL_Quit()