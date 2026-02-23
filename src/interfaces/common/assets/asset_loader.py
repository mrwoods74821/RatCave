from __future__ import annotations

import ctypes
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

        if not path.exists():
            raise FileNotFoundError(f"Asset path does not exist: {path}")

        surface = sdlimage.IMG_Load(str(path).encode("utf-8"))
        if not surface:
            raise RuntimeError(f"Failed to load image: {path}")

        texture = sdl2.SDL_CreateTextureFromSurface(self.renderer, surface)
        sdl2.SDL_FreeSurface(surface)

        if not texture:
            raise RuntimeError(f"Failed to create texture for: {path}")

        sdl2.SDL_SetTextureBlendMode(texture, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetTextureScaleMode(texture, sdl2.SDL_ScaleModeLinear)

        width = ctypes.c_int(0)
        height = ctypes.c_int(0)
        sdl2.SDL_QueryTexture(texture, None, None, ctypes.byref(width), ctypes.byref(height))
        if width.value <= 0 or height.value <= 0:
            sdl2.SDL_DestroyTexture(texture)
            raise RuntimeError(f"Invalid texture dimensions for: {path}")

        asset = TextureAsset(texture=texture, width=width.value, height=height.value)
        self._assets[key] = asset
        return asset

    def load_textures(self, prefix: str, paths: list[Path]) -> list[TextureAsset]:
        assets = []
        for i, path in enumerate(paths, start=1):
            assets.append(self.load_texture(f"{prefix}_{i}", path))
        return assets

    def destroy_all(self) -> None:
        for asset in self._assets.values():
            if asset.texture:
                sdl2.SDL_DestroyTexture(asset.texture)
        self._assets.clear()