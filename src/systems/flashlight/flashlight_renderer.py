from __future__ import annotations

import ctypes

import sdl2

from src.interfaces.common.assets.asset_loader import TextureAsset


class FlashlightRenderer:
    """Renders anchored beam + flashlight icon attached to mouse with smooth follow."""

    def __init__(self, renderer: int, width: int, height: int) -> None:
        self.renderer = renderer
        self.width = width
        self.height = height

        self._beam_asset: TextureAsset | None = None
        self._flashlight_asset: TextureAsset | None = None

        self._anchor_y_ratio = 1.14
        self._beam_scale = 1.25
        self._flashlight_scale = 1.1
        self._beam_angle_offset_deg = 90.0
        self._beam_alpha = 150
        self._flashlight_alpha = 170
        self._anchor_follow_y = 0.22

        # Smooth follow state
        self._smooth_x = float(width // 2)
        self._smooth_y = float(height // 2)
        self._smooth_beam_y = float(height) * self._anchor_y_ratio
        self._smooth_speed = 12.0

    def set_view_size(self, width: int, height: int) -> None:
        self.width = max(1, width)
        self.height = max(1, height)

    def set_assets(self, beam_asset: TextureAsset, flashlight_asset: TextureAsset) -> None:
        self._beam_asset = beam_asset
        self._flashlight_asset = flashlight_asset

    def get_anchor(self) -> tuple[int, int]:
        return self.width // 2, int(self.height * self._anchor_y_ratio)

    def _target_beam_y(self, mouse_y: int) -> float:
        _, base_y = self.get_anchor()
        below_center = max(0, int(mouse_y) - (self.height // 2))
        return float(base_y + below_center)

    def update(self, dt: float, mouse_x: int, mouse_y: int) -> None:
        factor = min(1.0, max(0.0, dt * self._smooth_speed))
        self._smooth_x += (float(mouse_x) - self._smooth_x) * factor
        self._smooth_y += (float(mouse_y) - self._smooth_y) * factor
        target_by = self._target_beam_y(mouse_y)
        self._smooth_beam_y += (target_by - self._smooth_beam_y) * factor

    def render(self, beam_angle_deg: float) -> None:
        if self._beam_asset:
            self._render_beam(beam_angle_deg + self._beam_angle_offset_deg)
        if self._flashlight_asset:
            self._render_flashlight()

    def _render_beam(self, beam_angle_deg: float) -> None:
        assert self._beam_asset is not None
        beam = self._beam_asset

        draw_w = max(1, int(beam.width * self._beam_scale))
        draw_h = max(1, int(beam.height * self._beam_scale))
        anchor_x = self.width // 2
        anchor_y = int(self._smooth_beam_y)

        # Pivot at beam base so the anchor stays fixed while aiming.
        center = sdl2.SDL_Point(draw_w // 2, max(0, draw_h - 1))
        dst = sdl2.SDL_Rect(anchor_x - center.x, anchor_y - center.y, draw_w, draw_h)
        sdl2.SDL_SetTextureBlendMode(beam.texture, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetTextureAlphaMod(beam.texture, self._beam_alpha)
        sdl2.SDL_RenderCopyEx(
            self.renderer,
            beam.texture,
            None,
            dst,
            beam_angle_deg,
            ctypes.byref(center),
            sdl2.SDL_FLIP_NONE,
        )
        sdl2.SDL_SetTextureAlphaMod(beam.texture, 255)

    def _render_flashlight(self) -> None:
        assert self._flashlight_asset is not None
        flashlight = self._flashlight_asset

        draw_w = max(1, int(flashlight.width * self._flashlight_scale))
        draw_h = max(1, int(flashlight.height * self._flashlight_scale))
        sx = int(self._smooth_x)
        sy = int(self._smooth_y)
        dst = sdl2.SDL_Rect(sx - (draw_w // 2), sy - (draw_h // 2), draw_w, draw_h)
        sdl2.SDL_SetTextureBlendMode(flashlight.texture, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetTextureAlphaMod(flashlight.texture, self._flashlight_alpha)
        sdl2.SDL_RenderCopy(self.renderer, flashlight.texture, None, dst)
        sdl2.SDL_SetTextureAlphaMod(flashlight.texture, 255)