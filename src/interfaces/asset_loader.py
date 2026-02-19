from __future__ import annotations

import ctypes
import time
from dataclasses import dataclass
from pathlib import Path

import sdl2
import sdl2.sdlimage as sdlimage


@dataclass
class TextureAsset:
    texture: int
    width: int
    height: int


class AssetLoader:
    def __init__(self, renderer: int) -> None:
        self.renderer = renderer
        self._assets: dict[str, TextureAsset] = {}

    def get(self, key: str) -> TextureAsset:
        if key not in self._assets:
            raise KeyError(f"Asset not loaded: {key}")
        return self._assets[key]

    def load_texture(self, key: str, path: Path) -> TextureAsset:
        if key in self._assets:
            return self._assets[key]

        surface = sdlimage.IMG_Load(str(path).encode("utf-8"))
        if not surface:
            raise RuntimeError(f"Failed to load image: {path}")

        texture = sdl2.SDL_CreateTextureFromSurface(self.renderer, surface)
        sdl2.SDL_FreeSurface(surface)

        if not texture:
            raise RuntimeError(f"Failed to create texture for: {path}")

        sdl2.SDL_SetTextureBlendMode(texture, sdl2.SDL_BLENDMODE_BLEND)

        width = ctypes.c_int(0)
        height = ctypes.c_int(0)
        sdl2.SDL_QueryTexture(texture, None, None, ctypes.byref(width), ctypes.byref(height))
        if width.value <= 0 or height.value <= 0:
            sdl2.SDL_DestroyTexture(texture)
            raise RuntimeError(f"Invalid texture dimensions for: {path}")

        asset = TextureAsset(texture=texture, width=width.value, height=height.value)
        self._assets[key] = asset
        return asset

    def show_warning_and_load(
        self,
        warning_path: Path,
        load_steps: list[tuple[str, Path]],
        window_w: int,
        window_h: int,
        warning_seconds: float = 1.0,
    ) -> None:
        warning_asset = self.load_texture("warning_screen", warning_path)

        event = sdl2.SDL_Event()
        start = time.perf_counter()
        step_index = 0

        while True:
            while sdl2.SDL_PollEvent(event):
                if event.type == sdl2.SDL_QUIT:
                    raise RuntimeError("Quit requested during warning/loading stage.")

            sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, 255)
            sdl2.SDL_RenderClear(self.renderer)

            dst = sdl2.SDL_Rect(0, 0, window_w, window_h)
            sdl2.SDL_RenderCopy(self.renderer, warning_asset.texture, None, dst)

            sdl2.SDL_RenderPresent(self.renderer)

            elapsed = time.perf_counter() - start
            if elapsed >= warning_seconds:
                break

            if step_index < len(load_steps):
                key, path = load_steps[step_index]
                self.load_texture(key, path)
                step_index += 1

            sdl2.SDL_Delay(10)

        while step_index < len(load_steps):
            key, path = load_steps[step_index]
            self.load_texture(key, path)
            step_index += 1

    def destroy_all(self) -> None:
        for asset in self._assets.values():
            if asset.texture:
                sdl2.SDL_DestroyTexture(asset.texture)
        self._assets.clear()