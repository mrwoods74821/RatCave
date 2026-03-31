from __future__ import annotations

import ctypes
from pathlib import Path
from typing import Optional

import sdl2
import sdl2.sdlttf as sdlttf

from src.interfaces.common.base_interface import BaseInterface
from src.interfaces.common.text_renderer import render_text
from src.interfaces.common.video_player import VideoTexturePlayer


class JumpscaresMenu(BaseInterface):
    def __init__(
        self,
        renderer: int,
        width: int,
        height: int,
        video_paths: list[Path],
        back_font: int,
    ) -> None:
        if len(video_paths) < 5:
            raise ValueError("Jumpscares menu expects 5 video paths in order.")

        self.renderer = renderer
        self.width = max(1, width)
        self.height = max(1, height)
        self.back_font = back_font

        self._entries = [
            ("Ricky", video_paths[0]),
            ("Jolly", video_paths[1]),
            ("Carry", video_paths[2]),
            ("Layla", video_paths[3]),
            ("Mascot", video_paths[4]),
        ]
        self._current_index = 0
        self._video_player = VideoTexturePlayer(renderer, self._entries[0][1], loop=False, audio_enabled=True)

        self._label_font_path = Path("assets/Fonts/sporty-pro-bold.otf")
        self._label_font_size = self._get_label_font_size()
        self._label_font = self._open_label_font(self._label_font_size)
        self._label_color = sdl2.SDL_Color(245, 245, 245, 255)
        self._label_shadow = sdl2.SDL_Color(0, 0, 0, 210)

        self._fade_alpha = 255
        self._fade_speed = 320.0
        self._exit_fade_active = False
        self._exit_fade_done = False

        self._left_arrow_rect: Optional[sdl2.SDL_Rect] = None
        self._right_arrow_rect: Optional[sdl2.SDL_Rect] = None
        self._arrow_textures: dict[tuple[int, int, str], int] = {}

        self._back_label: tuple[bytes, int, int, int, int] | None = None
        self._back_color = sdl2.SDL_Color(220, 220, 220, 255)
        self._back_hover_color = sdl2.SDL_Color(255, 255, 255, 255)

        sdl2.SDL_SetHint(sdl2.SDL_HINT_RENDER_SCALE_QUALITY, b"1")
        self._rebuild_back_layout()

    def _get_label_font_size(self) -> int:
        return max(18, int(self.height * 0.06))

    def _open_label_font(self, font_size: int) -> int:
        font = sdlttf.TTF_OpenFont(str(self._label_font_path).encode("utf-8"), font_size)
        if not font:
            raise RuntimeError("Failed to load jumpscares label font.")
        return font

    def _rebuild_back_layout(self) -> None:
        if not self.back_font:
            self._back_label = None
            return

        back_bytes = b"BACK"
        back_w = ctypes.c_int(0)
        back_h = ctypes.c_int(0)
        sdlttf.TTF_SizeUTF8(self.back_font, back_bytes, ctypes.byref(back_w), ctypes.byref(back_h))

        pad_x = int(self.width * 0.06)
        pad_y = int(self.height * 0.08)
        back_x = pad_x
        back_y = max(0, self.height - back_h.value - pad_y)
        self._back_label = (back_bytes, back_x, back_y, back_w.value, back_h.value)

    def _clear_arrow_textures(self) -> None:
        for texture in self._arrow_textures.values():
            sdl2.SDL_DestroyTexture(texture)
        self._arrow_textures.clear()

    def set_view_size(self, width: int, height: int) -> None:
        self.width = max(1, width)
        self.height = max(1, height)

        self._label_font_size = self._get_label_font_size()
        if self._label_font:
            sdlttf.TTF_CloseFont(self._label_font)
        self._label_font = self._open_label_font(self._label_font_size)

        self._clear_arrow_textures()
        self._rebuild_back_layout()

    def update_font(self, back_font: int) -> None:
        self.back_font = back_font
        self._rebuild_back_layout()

    def reset_fade(self) -> None:
        self._fade_alpha = 255
        self._exit_fade_active = False
        self._exit_fade_done = False

    def reset_video(self) -> None:
        """Reset the current video to the beginning."""
        if self._video_player:
            self._video_player.reset()

    def start_exit_fade(self) -> None:
        self._exit_fade_active = True
        self._exit_fade_done = False

    def exit_fade_complete(self) -> bool:
        return self._exit_fade_active and self._exit_fade_done

    def fade_in_complete(self) -> bool:
        return not self._exit_fade_active and self._fade_alpha <= 0

    def _set_index(self, new_index: int) -> None:
        self._current_index = new_index % len(self._entries)
        self._video_player.shutdown()
        self._video_player = VideoTexturePlayer(
            self.renderer,
            self._entries[self._current_index][1],
            loop=False,
            audio_enabled=True,
        )

    def update(self, dt: float) -> None:
        self._video_player.update(dt)

        if self._exit_fade_active:
            if self._fade_alpha < 255:
                self._fade_alpha = min(255, int(self._fade_alpha + self._fade_speed * dt))
            if self._fade_alpha >= 255:
                self._exit_fade_done = True
            return

        if self._fade_alpha > 0:
            self._fade_alpha = max(0, int(self._fade_alpha - self._fade_speed * dt))

    def _point_in_rect(self, x: int, y: int, rect: sdl2.SDL_Rect) -> bool:
        return x >= rect.x and x < (rect.x + rect.w) and y >= rect.y and y < (rect.y + rect.h)

    def handle_mouse_down(self, x: int, y: int) -> dict[str, object] | None:
        if self._exit_fade_active:
            return None

        if self._left_arrow_rect and self._point_in_rect(x, y, self._left_arrow_rect):
            self._set_index(self._current_index - 1)
            return {"type": "jumpscare_select", "name": self._entries[self._current_index][0]}

        if self._right_arrow_rect and self._point_in_rect(x, y, self._right_arrow_rect):
            self._set_index(self._current_index + 1)
            return {"type": "jumpscare_select", "name": self._entries[self._current_index][0]}

        if self._back_label:
            _text, bx, by, bw, bh = self._back_label
            if self._point_in_rect(x, y, sdl2.SDL_Rect(bx, by, bw, bh)):
                return {"type": "back_to_extras"}

        return None

    def is_point_over_any_button(self, x: int, y: int) -> bool:
        if self._exit_fade_active:
            return False
        if self._left_arrow_rect and self._point_in_rect(x, y, self._left_arrow_rect):
            return True
        if self._right_arrow_rect and self._point_in_rect(x, y, self._right_arrow_rect):
            return True
        if self._back_label:
            _text, bx, by, bw, bh = self._back_label
            if self._point_in_rect(x, y, sdl2.SDL_Rect(bx, by, bw, bh)):
                return True
        return False

    def _get_arrow_texture(self, renderer: int, rect: sdl2.SDL_Rect, direction: str) -> int | None:
        scale = 2
        key = (rect.w, rect.h, direction)
        if key in self._arrow_textures:
            return self._arrow_textures[key]

        tex_w = max(1, rect.w * scale)
        tex_h = max(1, rect.h * scale)
        texture = sdl2.SDL_CreateTexture(
            renderer,
            sdl2.SDL_PIXELFORMAT_RGBA8888,
            sdl2.SDL_TEXTUREACCESS_TARGET,
            tex_w,
            tex_h,
        )
        if not texture:
            return None

        sdl2.SDL_SetTextureBlendMode(texture, sdl2.SDL_BLENDMODE_BLEND)

        prev_target = sdl2.SDL_GetRenderTarget(renderer)
        sdl2.SDL_SetRenderTarget(renderer, texture)
        sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, 0)
        sdl2.SDL_RenderClear(renderer)

        self._render_gradient_arrow_texture(renderer, tex_w, tex_h, direction)

        sdl2.SDL_SetRenderTarget(renderer, prev_target)

        self._arrow_textures[key] = texture
        return texture

    def _render_gradient_arrow_texture(self, renderer: int, width: int, height: int, direction: str) -> None:
        sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
        for x in range(width):
            t = x / max(1, width - 1)
            if direction == "right":
                height_scale = 1.0 - t
                alpha_scale = t
            else:
                height_scale = t
                alpha_scale = 1.0 - t

            alpha = min(255, int(80 + (110 * alpha_scale)))
            strip_h = max(1, int(height * height_scale))
            strip_y = int((height - strip_h) / 2)

            sdl2.SDL_SetRenderDrawColor(renderer, 255, 255, 255, alpha)
            sdl2.SDL_RenderFillRect(renderer, sdl2.SDL_Rect(x, strip_y, 1, strip_h))

    def _render_gradient_arrow(self, renderer: int, rect: sdl2.SDL_Rect, direction: str) -> None:
        texture = self._get_arrow_texture(renderer, rect, direction)
        if not texture:
            return

        scale = 2
        src = sdl2.SDL_Rect(0, 0, rect.w * scale, rect.h * scale)
        sdl2.SDL_RenderCopy(renderer, texture, src, rect)

    def _render_scaled_text(
        self,
        renderer: int,
        font: int,
        text: bytes,
        color: sdl2.SDL_Color,
        x: int,
        y: int,
        scale: float,
    ) -> None:
        surface = sdlttf.TTF_RenderUTF8_Blended(font, text, color)
        if not surface:
            return

        texture = sdl2.SDL_CreateTextureFromSurface(renderer, surface)
        if texture:
            w = ctypes.c_int(0)
            h = ctypes.c_int(0)
            sdlttf.TTF_SizeUTF8(font, text, ctypes.byref(w), ctypes.byref(h))
            scaled_w = max(1, int(w.value * scale))
            scaled_h = max(1, int(h.value * scale))
            dst = sdl2.SDL_Rect(x, y - int((scaled_h - h.value) / 2), scaled_w, scaled_h)
            sdl2.SDL_RenderCopy(renderer, texture, None, dst)
            sdl2.SDL_DestroyTexture(texture)

        sdl2.SDL_FreeSurface(surface)

    def _render_label_and_arrows(self, renderer: int) -> None:
        name, _path = self._entries[self._current_index]
        label_bytes = name.encode("utf-8")
        label_w = ctypes.c_int(0)
        label_h = ctypes.c_int(0)
        sdlttf.TTF_SizeUTF8(self._label_font, label_bytes, ctypes.byref(label_w), ctypes.byref(label_h))

        label_x = int((self.width - label_w.value) / 2)
        label_y = int(self.height * 0.12)

        shadow_offset = max(1, int(self.height * 0.004))
        render_text(
            renderer,
            self._label_font,
            label_bytes,
            self._label_shadow,
            label_x + shadow_offset,
            label_y + shadow_offset,
        )
        render_text(renderer, self._label_font, label_bytes, self._label_color, label_x, label_y)

        arrow_pad = max(12, int(self.height * 0.016))
        arrow_h = int(label_h.value * 0.7)
        arrow_w = max(12, int(label_h.value * 0.9))
        arrow_y = label_y + int((label_h.value - arrow_h) / 2)
        left_x = label_x - arrow_pad - arrow_w
        right_x = label_x + label_w.value + arrow_pad

        self._left_arrow_rect = sdl2.SDL_Rect(left_x, arrow_y, arrow_w, arrow_h)
        self._right_arrow_rect = sdl2.SDL_Rect(right_x, arrow_y, arrow_w, arrow_h)

        self._render_gradient_arrow(renderer, self._left_arrow_rect, direction="left")
        self._render_gradient_arrow(renderer, self._right_arrow_rect, direction="right")

    def _render_back_button(self, renderer: int) -> None:
        if not self._back_label:
            return

        mouse_x = ctypes.c_int(0)
        mouse_y = ctypes.c_int(0)
        sdl2.SDL_GetMouseState(ctypes.byref(mouse_x), ctypes.byref(mouse_y))

        text, bx, by, bw, bh = self._back_label
        hovered = self._point_in_rect(mouse_x.value, mouse_y.value, sdl2.SDL_Rect(bx, by, bw, bh))
        color = self._back_hover_color if hovered else self._back_color
        self._render_scaled_text(renderer, self.back_font, text, color, bx, by, 1.0)

    def render(self, renderer: int) -> None:
        self._video_player.render(renderer, self.width, self.height)
        self._render_label_and_arrows(renderer)
        self._render_back_button(renderer)
        self._render_fade_overlay(renderer)

    def _render_fade_overlay(self, renderer: int) -> None:
        if self._fade_alpha <= 0:
            return

        sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, self._fade_alpha)
        rect = sdl2.SDL_Rect(0, 0, self.width, self.height)
        sdl2.SDL_RenderFillRect(renderer, rect)

    def shutdown(self) -> None:
        self._video_player.shutdown()
        self._clear_arrow_textures()
        if self._label_font:
            sdlttf.TTF_CloseFont(self._label_font)
            self._label_font = None