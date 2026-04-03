from __future__ import annotations

import ctypes

import sdl2

from src.interfaces.common.assets.asset_loader import TextureAsset


class FlashlightRenderer:
    """Renders flashlight illumination revealing the lit background within the beam cone."""

    def __init__(self, renderer: int, width: int, height: int) -> None:
        self.renderer = renderer
        self.width = width
        self.height = height

        self._beam_asset: TextureAsset | None = None
        self._flashlight_asset: TextureAsset | None = None

        self._beam_scale = 1.25
        self._flashlight_scale = 1.5
        self._beam_angle_offset_deg = 90.0
        self._flashlight_alpha = 170

        # Illumination settings
        self._beam_cone_width = 420
        self._beam_cone_height = 900
        self._beam_softness = 0.65
        self._beam_brightness = 230

        # Smooth follow state
        self._smooth_x = float(width // 2)
        self._smooth_y = float(height // 2)
        self._smooth_beam_y = float(height) * 1.14
        self._smooth_speed = 12.0

        # Cached render target for illumination compositing
        self._mask_texture: int | None = None
        self._mask_w = 0
        self._mask_h = 0

        # Cached cone texture (regenerated only when parameters change)
        self._cone_texture: int | None = None
        self._cone_w = 0
        self._cone_h = 0

    def set_view_size(self, width: int, height: int) -> None:
        self.width = max(1, width)
        self.height = max(1, height)
        self._invalidate_mask()

    def set_assets(self, beam_asset: TextureAsset, flashlight_asset: TextureAsset) -> None:
        self._beam_asset = beam_asset
        self._flashlight_asset = flashlight_asset

    def _invalidate_mask(self) -> None:
        if self._mask_texture is not None:
            sdl2.SDL_DestroyTexture(self._mask_texture)
            self._mask_texture = None
            self._mask_w = 0
            self._mask_h = 0

    def _get_cone_texture(self, w: int, h: int) -> int | None:
        """Get or create the cached cone gradient texture."""
        if self._cone_texture is not None and self._cone_w == w and self._cone_h == h:
            return self._cone_texture

        if self._cone_texture is not None:
            sdl2.SDL_DestroyTexture(self._cone_texture)

        surf = self._create_cone_surface(w, h)
        if surf is None:
            return None

        tex = sdl2.SDL_CreateTextureFromSurface(self.renderer, surf)
        sdl2.SDL_FreeSurface(surf)
        if not tex:
            return None

        sdl2.SDL_SetTextureBlendMode(tex, sdl2.SDL_BLENDMODE_ADD)
        self._cone_texture = tex
        self._cone_w = w
        self._cone_h = h
        return tex

    def _ensure_mask_texture(self, w: int, h: int) -> int:
        if self._mask_texture is not None and self._mask_w == w and self._mask_h == h:
            return self._mask_texture

        self._invalidate_mask()
        tex = sdl2.SDL_CreateTexture(
            self.renderer,
            sdl2.SDL_PIXELFORMAT_ARGB8888,
            sdl2.SDL_TEXTUREACCESS_TARGET,
            w, h,
        )
        if not tex:
            raise RuntimeError("Failed to create flashlight mask texture")

        sdl2.SDL_SetTextureBlendMode(tex, sdl2.SDL_BLENDMODE_BLEND)
        self._mask_texture = tex
        self._mask_w = w
        self._mask_h = h
        return tex

    def _get_target_beam_y(self, mouse_y: int) -> float:
        base_y = self.height * 1.14
        below_center = max(0, int(mouse_y) - (self.height // 2))
        return float(base_y + below_center)

    def update(self, dt: float, mouse_x: int, mouse_y: int) -> None:
        factor = min(1.0, max(0.0, dt * self._smooth_speed))
        self._smooth_x += (float(mouse_x) - self._smooth_x) * factor
        self._smooth_y += (float(mouse_y) - self._smooth_y) * factor
        target_by = self._get_target_beam_y(mouse_y)
        self._smooth_beam_y += (target_by - self._smooth_beam_y) * factor

    def render_illumination(self, lit_texture: int, lit_dst: sdl2.SDL_Rect, beam_angle_deg: float) -> None:
        """Render the lit background masked to the flashlight beam cone.

        1. Draw lit BG onto off-screen mask texture.
        2. Cover it with opaque black.
        3. Additively blend the white cone to punch through the black.
        4. Composite the mask onto the scene with additive blending.
        """
        mask_tex = self._ensure_mask_texture(self.width, self.height)

        # Build masked illumination on render target
        prev_target = sdl2.SDL_GetRenderTarget(self.renderer)
        sdl2.SDL_SetRenderTarget(self.renderer, mask_tex)

        # Clear to transparent
        sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, 0)
        sdl2.SDL_RenderClear(self.renderer)

        # Draw the lit background in full color
        sdl2.SDL_SetTextureBlendMode(lit_texture, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetTextureAlphaMod(lit_texture, 255)
        sdl2.SDL_RenderCopy(self.renderer, lit_texture, None, lit_dst)

        # Cover everything with opaque black
        sdl2.SDL_SetRenderDrawBlendMode(self.renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, 255)
        full_rect = sdl2.SDL_Rect(0, 0, self.width, self.height)
        sdl2.SDL_RenderFillRect(self.renderer, full_rect)

        # Punch through the black with the additive cone
        self._draw_beam_cone(beam_angle_deg + self._beam_angle_offset_deg)

        # Composite onto main render target
        sdl2.SDL_SetRenderTarget(self.renderer, prev_target)

        # Additive blend: illuminated areas add color to the dark scene
        sdl2.SDL_SetTextureBlendMode(mask_tex, sdl2.SDL_BLENDMODE_ADD)
        screen_rect = sdl2.SDL_Rect(0, 0, self.width, self.height)
        sdl2.SDL_RenderCopy(self.renderer, mask_tex, None, screen_rect)

        # Reset blend mode for next frame
        sdl2.SDL_SetTextureBlendMode(mask_tex, sdl2.SDL_BLENDMODE_BLEND)

    def _draw_beam_cone(self, beam_angle_deg: float) -> None:
        """Draw the cached cone texture at the current beam position and angle."""
        cone_w = self._beam_cone_width
        cone_h = self._beam_cone_height
        anchor_x = self.width // 2
        anchor_y = int(self._smooth_beam_y)

        cone_tex = self._get_cone_texture(cone_w, cone_h)
        if cone_tex is None:
            return

        center = sdl2.SDL_Point(cone_w // 2, cone_h - 1)
        dst = sdl2.SDL_Rect(anchor_x - center.x, anchor_y - center.y, cone_w, cone_h)

        sdl2.SDL_RenderCopyEx(
            self.renderer,
            cone_tex,
            None,
            dst,
            beam_angle_deg,
            ctypes.byref(center),
            sdl2.SDL_FLIP_NONE,
        )

    def _create_cone_surface(self, w: int, h: int) -> int | None:
        """Create a surface with a soft cone gradient (bright center fading to transparent)."""
        surf = sdl2.SDL_CreateRGBSurface(
            0, w, h, 32,
            0x00FF0000,
            0x0000FF00,
            0x000000FF,
            0xFF000000,
        )
        if not surf:
            return None

        pixels = sdl2.SDL_LockSurface(surf)
        if not pixels:
            sdl2.SDL_FreeSurface(surf)
            return None

        try:
            buf = ctypes.cast(pixels, ctypes.POINTER(ctypes.c_uint8))
            pitch = surf.contents.pitch
            brightness = self._beam_brightness
            softness = max(0.01, self._beam_softness)

            cx = w / 2.0
            for y in range(h):
                t = y / max(1, h - 1)
                cone_radius = cx * (1.0 - t ** 0.7)
                if cone_radius < 1.0:
                    cone_radius = 1.0

                row_offset = y * pitch
                for x in range(w):
                    dx = abs(x - cx)
                    norm_dist = dx / cone_radius

                    if norm_dist <= 1.0:
                        edge = min(1.0, norm_dist / softness)
                        alpha_f = 1.0 - edge * edge * (3.0 - 2.0 * edge)
                    else:
                        alpha_f = 0.0

                    alpha_f *= min(1.0, (1.0 - t) * 1.8)
                    alpha = max(0, min(255, int(alpha_f * brightness)))

                    idx = row_offset + x * 4
                    buf[idx] = alpha       # B
                    buf[idx + 1] = alpha   # G
                    buf[idx + 2] = alpha   # R
                    buf[idx + 3] = alpha   # A
        finally:
            sdl2.SDL_UnlockSurface(surf)

        return surf

    def render_beam_and_icon(self, beam_angle_deg: float) -> None:
        """Render the beam glow and flashlight icon on top of everything."""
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

        center = sdl2.SDL_Point(draw_w // 2, max(0, draw_h - 1))
        dst = sdl2.SDL_Rect(anchor_x - center.x, anchor_y - center.y, draw_w, draw_h)
        sdl2.SDL_SetTextureBlendMode(beam.texture, sdl2.SDL_BLENDMODE_ADD)
        sdl2.SDL_SetTextureAlphaMod(beam.texture, 120)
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

    def shutdown(self) -> None:
        self._invalidate_mask()
        if self._cone_texture is not None:
            sdl2.SDL_DestroyTexture(self._cone_texture)
            self._cone_texture = None
            self._cone_w = 0
            self._cone_h = 0