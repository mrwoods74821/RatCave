from __future__ import annotations

import sdl2

from src.interfaces.common.assets.asset_loader import AssetLoader, TextureAsset
from src.systems.areas.area_registry import AreaDefinition


class AreaBackgroundRenderer:
    def __init__(self, renderer: int, loader: AssetLoader, width: int, height: int) -> None:
        self.renderer = renderer
        self.loader = loader
        self.width = width
        self.height = height
        self._current_area_id: str | None = None
        self._current_asset: TextureAsset | None = None

    def set_view_size(self, width: int, height: int) -> None:
        self.width = max(1, width)
        self.height = max(1, height)

    def set_area(self, area: AreaDefinition) -> None:
        if self._current_area_id == area.area_id and self._current_asset is not None:
            return

        key = f"area_bg::{area.area_id}"
        self._current_asset = self.loader.load_texture(key, area.background_path)
        self._current_area_id = area.area_id

    def render(self) -> None:
        if not self._current_asset:
            return

        asset = self._current_asset
        scale = max(self.width / asset.width, self.height / asset.height)
        draw_w = int(asset.width * scale)
        draw_h = int(asset.height * scale)
        draw_x = (self.width - draw_w) // 2
        draw_y = (self.height - draw_h) // 2

        dst = sdl2.SDL_Rect(draw_x, draw_y, draw_w, draw_h)
        sdl2.SDL_RenderCopy(self.renderer, asset.texture, None, dst)
