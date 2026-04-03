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
        self._lit_asset: TextureAsset | None = None
        self._has_lit: bool = False
        self._parallax_x = 0.0
        self._parallax_max = 0.18
        self._parallax_overscan = 1.24

    def set_view_size(self, width: int, height: int) -> None:
        self.width = max(1, width)
        self.height = max(1, height)

    def set_area(self, area: AreaDefinition) -> None:
        if self._current_area_id == area.area_id and self._current_asset is not None:
            self._parallax_overscan = max(1.0, area.parallax_overscan)
            return

        key = f"area_bg::{area.area_id}"
        self._current_asset = self.loader.load_texture(key, area.background_path)
        self._current_area_id = area.area_id
        self._parallax_overscan = max(1.0, area.parallax_overscan)

        # Load lit background if available
        if area.lit_background_path is not None:
            lit_key = f"area_bg_lit::{area.area_id}"
            self._lit_asset = self.loader.load_texture(lit_key, area.lit_background_path)
            self._has_lit = True
        else:
            self._lit_asset = None
            self._has_lit = False

    @property
    def lit_asset(self) -> TextureAsset | None:
        return self._lit_asset

    @property
    def has_lit(self) -> bool:
        return self._has_lit

    def set_parallax(self, x_offset: float, max_offset_ratio: float) -> None:
        self._parallax_x = max(-1.0, min(1.0, float(x_offset)))
        self._parallax_max = max(0.0, min(0.45, float(max_offset_ratio)))

    def get_draw_rect(self) -> sdl2.SDL_Rect:
        """Return the current draw rect for the background (used for aligned overlays)."""
        if not self._current_asset:
            return sdl2.SDL_Rect(0, 0, self.width, self.height)

        asset = self._current_asset
        scale = max(self.width / asset.width, self.height / asset.height) * self._parallax_overscan
        draw_w = max(1, int(asset.width * scale))
        draw_h = max(1, int(asset.height * scale))
        draw_y = (self.height - draw_h) // 2

        max_pan_total = max(0, draw_w - self.width)
        max_pan_safe = int(max_pan_total * self._parallax_max)
        offset = int((self._parallax_x * 0.5 + 0.5) * max_pan_safe)
        draw_x = -offset

        return sdl2.SDL_Rect(draw_x, draw_y, draw_w, draw_h)

    def render_lit(self) -> None:
        """Render the lit background at the same position as the dark background."""
        if not self._lit_asset:
            return

        dst = self.get_draw_rect()
        sdl2.SDL_RenderCopy(self.renderer, self._lit_asset.texture, None, dst)

    def render(self) -> None:
        if not self._current_asset:
            return

        dst = self.get_draw_rect()
        sdl2.SDL_RenderCopy(self.renderer, self._current_asset.texture, None, dst)