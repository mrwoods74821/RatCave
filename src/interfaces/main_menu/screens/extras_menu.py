from __future__ import annotations

import ctypes
from pathlib import Path
from typing import Optional

import sdl2
import sdl2.sdlttf as sdlttf

from src.interfaces.common.assets.asset_loader import TextureAsset
from src.interfaces.common.base_interface import BaseInterface
from src.interfaces.common.text_renderer import render_text
from src.interfaces.common.video_player import VideoTexturePlayer


class ExtrasMenu(BaseInterface):
    def __init__(
        self,
        renderer: int,
        width: int,
        height: int,
        video_path: Path,
        ricky_frames: list[TextureAsset],
        jolly_frames: list[TextureAsset],
        carry_frames: list[TextureAsset],
        sally_frames: list[TextureAsset],
        layla_frames: list[TextureAsset],
    ) -> None:
        self.renderer = renderer
        self.width = max(1, width)
        self.height = max(1, height)

        self._video_player = VideoTexturePlayer(renderer, video_path, loop=True, audio_enabled=False)
        self._characters = [
            ("Ricky", ricky_frames),
            ("Jolly", jolly_frames),
            ("Carry", carry_frames),
            ("Sally", sally_frames),
            ("Layla", layla_frames),
        ]
        self._character_index = 0
        self._character_frame_index = 0
        self._character_frame_timer = 0.0
        self._character_frame_seconds = 1.0 / 24.0
        self._left_arrow_rect: sdl2.SDL_Rect | None = None
        self._right_arrow_rect: sdl2.SDL_Rect | None = None
        self._arrow_textures: dict[tuple[int, int, str], int] = {}
        sdl2.SDL_SetHint(sdl2.SDL_HINT_RENDER_SCALE_QUALITY, b"1")

        self._fade_alpha = 255
        self._fade_speed = 320.0
        self._exit_fade_active = False
        self._exit_fade_done = False

        self._label_font_path = Path("assets/Fonts/Mobicrg.otf")
        self._label_font_size = self._get_label_font_size()
        self._label_font = self._open_label_font(self._label_font_size)

        self._character_font_path = Path("assets/Fonts/sporty-pro-bold.otf")
        self._character_font_size = self._get_character_font_size()
        self._character_font = self._open_character_font(self._character_font_size)
        self._character_color = sdl2.SDL_Color(245, 245, 245, 255)

        self._base_alpha = 165
        self._hover_alpha = 255
        self._base_scale = 1.0
        self._hover_scale = 1.08
        self._anim_speed = 8.0

        self._buttons = [
            ("characters", "CHARACTERS"),
            ("jumpscares", "JUMPSCARES"),
            ("behind_scenes", "BEHIND THE SCENES"),
            ("evolution", "EVOLUTION"),
            ("collectibles", "COLLECTIBLE ITEMS"),
            ("arcade_games", "ARCADE GAMES"),
        ]

        self._button_layout: list[tuple[str, bytes, int, int, int, int]] = []
        self._button_scales: list[float] = []
        self._button_alphas: list[float] = []

        self._selected_index: Optional[int] = 0
        self._hover_index: Optional[int] = None
        self._back_label: tuple[bytes, int, int, int, int] | None = None
        self._back_scale = self._base_scale
        self._back_alpha = float(self._base_alpha)
        self._back_hovered = False

        self._rebuild_layouts()

    def _get_label_font_size(self) -> int:
        return max(16, int(self.height * 0.045))

    def _get_character_font_size(self) -> int:
        return max(18, int(self.height * 0.06))

    def _open_label_font(self, font_size: int) -> int:
        font = sdlttf.TTF_OpenFont(str(self._label_font_path).encode("utf-8"), font_size)
        if not font:
            raise RuntimeError("Failed to load extras menu label font.")
        return font

    def _open_character_font(self, font_size: int) -> int:
        font = sdlttf.TTF_OpenFont(str(self._character_font_path).encode("utf-8"), font_size)
        if not font:
            raise RuntimeError("Failed to load character font for extras menu.")
        return font

    def _get_current_character(self) -> tuple[str, list[TextureAsset]]:
        return self._characters[self._character_index]

    def _set_character_index(self, new_index: int) -> None:
        self._character_index = new_index % len(self._characters)
        _name, frames = self._get_current_character()
        if frames:
            self._character_frame_index = self._character_frame_index % len(frames)
        self._character_frame_timer = min(self._character_frame_timer, self._character_frame_seconds)

    def _rebuild_layouts(self) -> None:
        self._button_layout = []
        self._button_scales = []
        self._button_alphas = []
        self._left_arrow_rect = None
        self._right_arrow_rect = None

        start_y = int(self.height * 0.28)
        spacing = int(self.height * 0.075)
        x = int(self.width * 0.08)

        for idx, (button_id, label) in enumerate(self._buttons):
            label_bytes = label.encode("utf-8")
            text_w = ctypes.c_int(0)
            text_h = ctypes.c_int(0)
            sdlttf.TTF_SizeUTF8(self._label_font, label_bytes, ctypes.byref(text_w), ctypes.byref(text_h))
            y = start_y + (idx * spacing)
            self._button_layout.append((button_id, label_bytes, x, y, text_w.value, text_h.value))
            self._button_scales.append(self._base_scale)
            self._button_alphas.append(float(self._base_alpha))

        back_bytes = b"BACK"
        back_w = ctypes.c_int(0)
        back_h = ctypes.c_int(0)
        sdlttf.TTF_SizeUTF8(self._label_font, back_bytes, ctypes.byref(back_w), ctypes.byref(back_h))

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

        self._character_font_size = self._get_character_font_size()
        if self._character_font:
            sdlttf.TTF_CloseFont(self._character_font)
        self._character_font = self._open_character_font(self._character_font_size)

        self._clear_arrow_textures()
        self._rebuild_layouts()

    def reset_fade(self) -> None:
        self._fade_alpha = 255
        self._exit_fade_active = False
        self._exit_fade_done = False
        self._selected_index = 0

    def start_exit_fade(self) -> None:
        self._exit_fade_active = True
        self._exit_fade_done = False

    def exit_fade_complete(self) -> bool:
        return self._exit_fade_active and self._exit_fade_done

    def fade_in_complete(self) -> bool:
        return not self._exit_fade_active and self._fade_alpha <= 0

    def _point_in_rect(self, x: int, y: int, rect: sdl2.SDL_Rect) -> bool:
        return x >= rect.x and x < (rect.x + rect.w) and y >= rect.y and y < (rect.y + rect.h)

    def _get_hover_index(self, mouse_x: int, mouse_y: int) -> Optional[int]:
        for idx, (_button_id, _label, x, y, w, h) in enumerate(self._button_layout):
            rect = sdl2.SDL_Rect(x, y, w, h)
            if self._point_in_rect(mouse_x, mouse_y, rect):
                return idx
        return None

    def _is_characters_selected(self) -> bool:
        if self._selected_index is None:
            return False
        if self._selected_index < 0 or self._selected_index >= len(self._buttons):
            return False
        return self._buttons[self._selected_index][0] == "characters"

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

        _name, frames = self._get_current_character()
        if frames and self._is_characters_selected():
            self._character_frame_timer += dt
            while self._character_frame_timer >= self._character_frame_seconds:
                self._character_frame_timer -= self._character_frame_seconds
                self._character_frame_index = (self._character_frame_index + 1) % len(frames)

        mouse_x = ctypes.c_int(0)
        mouse_y = ctypes.c_int(0)
        sdl2.SDL_GetMouseState(ctypes.byref(mouse_x), ctypes.byref(mouse_y))
        self._hover_index = self._get_hover_index(mouse_x.value, mouse_y.value)

        self._back_hovered = False
        if self._back_label:
            _text, bx, by, bw, bh = self._back_label
            self._back_hovered = self._point_in_rect(mouse_x.value, mouse_y.value, sdl2.SDL_Rect(bx, by, bw, bh))

        lerp_t = min(1.0, dt * self._anim_speed)

        for idx in range(len(self._button_layout)):
            active = idx == self._hover_index or idx == self._selected_index
            target_scale = self._hover_scale if active else self._base_scale
            target_alpha = self._hover_alpha if active else self._base_alpha

            self._button_scales[idx] += (target_scale - self._button_scales[idx]) * lerp_t
            self._button_alphas[idx] += (target_alpha - self._button_alphas[idx]) * lerp_t

        back_target_scale = self._hover_scale if self._back_hovered else self._base_scale
        back_target_alpha = self._hover_alpha if self._back_hovered else self._base_alpha
        self._back_scale += (back_target_scale - self._back_scale) * lerp_t
        self._back_alpha += (back_target_alpha - self._back_alpha) * lerp_t

    def handle_mouse_down(self, x: int, y: int) -> dict[str, object] | None:
        if self._exit_fade_active:
            return None

        if self._is_characters_selected():
            if self._left_arrow_rect and self._point_in_rect(x, y, self._left_arrow_rect):
                self._set_character_index(self._character_index - 1)
                return {"type": "extras_character", "character": self._get_current_character()[0]}

            if self._right_arrow_rect and self._point_in_rect(x, y, self._right_arrow_rect):
                self._set_character_index(self._character_index + 1)
                return {"type": "extras_character", "character": self._get_current_character()[0]}

        if self._back_label:
            _text, bx, by, bw, bh = self._back_label
            if self._point_in_rect(x, y, sdl2.SDL_Rect(bx, by, bw, bh)):
                return {"type": "back_to_main"}

        for idx, (button_id, _label_bytes, bx, by, bw, bh) in enumerate(self._button_layout):
            if self._point_in_rect(x, y, sdl2.SDL_Rect(bx, by, bw, bh)):
                self._selected_index = idx
                return {"type": "extras_select", "button": button_id}

        return None

    def is_point_over_any_button(self, x: int, y: int) -> bool:
        if self._exit_fade_active:
            return False

        if self._is_characters_selected():
            if self._left_arrow_rect and self._point_in_rect(x, y, self._left_arrow_rect):
                return True
            if self._right_arrow_rect and self._point_in_rect(x, y, self._right_arrow_rect):
                return True

        if self._back_label:
            _text, bx, by, bw, bh = self._back_label
            if self._point_in_rect(x, y, sdl2.SDL_Rect(bx, by, bw, bh)):
                return True
        for _button_id, _label, bx, by, bw, bh in self._button_layout:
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

    def _render_character_preview(self, renderer: int) -> None:
        self._left_arrow_rect = None
        self._right_arrow_rect = None

        if not self._is_characters_selected():
            return

        character_name, frames = self._get_current_character()
        if not frames:
            return

        frame = frames[self._character_frame_index]
        right_pad = int(self.width * 0.05)
        panel_left = int(self.width * 0.34)
        panel_width = max(1, self.width - panel_left - right_pad)

        max_height = int(self.height * 0.78)
        max_width = int(panel_width * 1.05)
        scale = min(max_height / max(1, frame.height), max_width / max(1, frame.width))

        draw_w = int(frame.width * scale)
        draw_h = int(frame.height * scale)

        center_x = panel_left + int((panel_width - draw_w) / 2)
        center_y = int((self.height - draw_h) / 2) + int(self.height * 0.04)

        label_bytes = character_name.encode("utf-8")
        label_w = ctypes.c_int(0)
        label_h = ctypes.c_int(0)
        sdlttf.TTF_SizeUTF8(self._character_font, label_bytes, ctypes.byref(label_w), ctypes.byref(label_h))
        label_x = panel_left + int((panel_width - label_w.value) / 2)
        label_y = max(0, center_y - label_h.value - int(self.height * 0.04))
        shadow_color = sdl2.SDL_Color(0, 0, 0, 200)
        shadow_offset = max(1, int(self.height * 0.004))
        render_text(
            renderer,
            self._character_font,
            label_bytes,
            shadow_color,
            label_x + shadow_offset,
            label_y + shadow_offset,
        )
        render_text(renderer, self._character_font, label_bytes, self._character_color, label_x, label_y)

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

        dst = sdl2.SDL_Rect(center_x, center_y, draw_w, draw_h)
        sdl2.SDL_RenderCopy(renderer, frame.texture, None, dst)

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

    def render(self, renderer: int) -> None:
        self._video_player.render(renderer, self.width, self.height)

        for idx, (_button_id, label_bytes, x, y, _w, _h) in enumerate(self._button_layout):
            alpha = int(max(0.0, min(255.0, self._button_alphas[idx])))
            color = sdl2.SDL_Color(255, 255, 255, alpha)
            self._render_scaled_text(
                renderer,
                self._label_font,
                label_bytes,
                color,
                x,
                y,
                self._button_scales[idx],
            )

        self._render_character_preview(renderer)

        if self._back_label:
            text, bx, by, _bw, _bh = self._back_label
            alpha = int(max(0.0, min(255.0, self._back_alpha)))
            color = sdl2.SDL_Color(255, 255, 255, alpha)
            self._render_scaled_text(renderer, self._label_font, text, color, bx, by, self._back_scale)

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
        if self._character_font:
            sdlttf.TTF_CloseFont(self._character_font)
            self._character_font = None