from __future__ import annotations

import ctypes
from dataclasses import dataclass
from pathlib import Path

import sdl2
import sdl2.sdlttf as sdlttf

from src.interfaces.common.assets.asset_loader import TextureAsset
from src.interfaces.common.base_interface import BaseInterface
from src.interfaces.common.text_renderer import render_text
from src.interfaces.common.video_player import VideoTexturePlayer


@dataclass(frozen=True)
class CustomNightAssets:
    carry: list[TextureAsset]
    jolly: list[TextureAsset]
    layla: list[TextureAsset]
    ricky: list[TextureAsset]
    sally: list[TextureAsset]


class CustomNightMenu(BaseInterface):
    def __init__(
        self,
        renderer: int,
        width: int,
        height: int,
        video_path: Path,
        assets: CustomNightAssets,
        back_font: int,
    ) -> None:
        self.renderer = renderer
        self.width = width
        self.height = height
        self.assets = assets
        self.back_font = back_font

        self._video_player = VideoTexturePlayer(renderer, video_path, loop=True, audio_enabled=False)
        self._fade_alpha = 255
        self._fade_speed = 320.0
        self._exit_fade_active = False
        self._exit_fade_done = False

        self._label_font_path = Path("assets/Fonts/Mobicrg.otf")
        self._label_font_size = self._get_label_font_size()
        self._label_font = self._open_label_font(self._label_font_size)
        self._label_color = sdl2.SDL_Color(235, 235, 235, 255)

        self._levels = [0, 0, 0, 0, 0]
        self._frame_indices = [0 for _ in self._levels]
        self._frame_prev_indices = [0 for _ in self._levels]
        self._frame_fade_t = [1.0 for _ in self._levels]
        self._frame_fade_seconds = 0.2

        self._back_label: tuple[bytes, int, int, int, int] | None = None
        self._back_color = sdl2.SDL_Color(220, 220, 220, 255)
        self._back_hover_color = sdl2.SDL_Color(255, 255, 255, 255)
        self._rebuild_back_layout()

    def set_view_size(self, width: int, height: int) -> None:
        self.width = max(1, width)
        self.height = max(1, height)
        self._label_font_size = self._get_label_font_size()
        if self._label_font:
            sdlttf.TTF_CloseFont(self._label_font)
        self._label_font = self._open_label_font(self._label_font_size)
        self._rebuild_back_layout()

    def update_font(self, back_font: int) -> None:
        self.back_font = back_font
        self._rebuild_back_layout()

    def _get_label_font_size(self) -> int:
        return max(12, int(self.height * 0.035))

    @staticmethod
    def _frame_index_for_level(level: int) -> int:
        if level >= 20:
            return 2
        if level >= 10:
            return 1
        return 0

    def _open_label_font(self, font_size: int) -> int:
        font = sdlttf.TTF_OpenFont(str(self._label_font_path).encode("utf-8"), font_size)
        if not font:
            raise RuntimeError("Failed to load custom night label font.")
        return font

    def _rebuild_back_layout(self) -> None:
        if not self.back_font:
            self._back_label = None
            return

        back_bytes = b"Back"
        back_w = ctypes.c_int(0)
        back_h = ctypes.c_int(0)
        sdlttf.TTF_SizeUTF8(self.back_font, back_bytes, ctypes.byref(back_w), ctypes.byref(back_h))

        pad_x = int(self.width * 0.05)
        pad_y = int(self.height * 0.06)
        back_x = pad_x
        back_y = max(0, self.height - back_h.value - pad_y)

        self._back_label = (back_bytes, back_x, back_y, back_w.value, back_h.value)

    def _reset_levels(self) -> None:
        self._levels = [0 for _ in self._levels]
        self._frame_indices = [0 for _ in self._levels]
        self._frame_prev_indices = [0 for _ in self._levels]
        self._frame_fade_t = [1.0 for _ in self._levels]

    def reset_fade(self) -> None:
        self._fade_alpha = 255
        self._exit_fade_active = False
        self._exit_fade_done = False

    def start_exit_fade(self) -> None:
        self._exit_fade_active = True
        self._exit_fade_done = False

    def exit_fade_complete(self) -> bool:
        return self._exit_fade_active and self._exit_fade_done

    def update(self, dt: float) -> None:
        self._video_player.update(dt)
        if self._exit_fade_active:
            if self._fade_alpha < 255:
                self._fade_alpha = min(255, int(self._fade_alpha + self._fade_speed * dt))
            if self._fade_alpha >= 255:
                self._exit_fade_done = True
                self._reset_levels()
            return

        if self._fade_alpha > 0:
            self._fade_alpha = max(0, int(self._fade_alpha - self._fade_speed * dt))

        fade_speed = 1.0 / max(0.001, self._frame_fade_seconds)
        for idx, level in enumerate(self._levels):
            desired_index = self._frame_index_for_level(level)
            if desired_index != self._frame_indices[idx]:
                self._frame_prev_indices[idx] = self._frame_indices[idx]
                self._frame_indices[idx] = desired_index
                self._frame_fade_t[idx] = 0.0

            if self._frame_fade_t[idx] < 1.0:
                self._frame_fade_t[idx] = min(1.0, self._frame_fade_t[idx] + (dt * fade_speed))

    def handle_mouse_down(self, x: int, y: int) -> dict[str, object] | None:
        if self._exit_fade_active:
            return None

        if self._handle_character_click(x, y):
            return {"type": "custom_night_level"}

        if not self._back_label:
            return None

        _text, bx, by, bw, bh = self._back_label
        if x >= bx and x < (bx + bw) and y >= by and y < (by + bh):
            return {"type": "back_to_main"}
        return None

    def is_point_over_back(self, x: int, y: int) -> bool:
        if not self._back_label:
            return False
        _text, bx, by, bw, bh = self._back_label
        return x >= bx and x < (bx + bw) and y >= by and y < (by + bh)

    def _handle_character_click(self, x: int, y: int) -> bool:
        rects = self._get_character_rects()
        if not rects:
            return False

        for idx, rect in enumerate(rects):
            if x >= rect.x and x < (rect.x + rect.w) and y >= rect.y and y < (rect.y + rect.h):
                if self._levels[idx] >= 20:
                    self._levels[idx] = 0
                else:
                    self._levels[idx] += 1
                return True
        return False

    def render(self, renderer: int) -> None:
        self._video_player.render(renderer, self.width, self.height)
        self._render_character_row(renderer)
        self._render_back_button(renderer)
        self._render_fade_overlay(renderer)

    def _render_character_row(self, renderer: int) -> None:
        assets = [self.assets.carry, self.assets.jolly, self.assets.layla, self.assets.ricky, self.assets.sally]
        names = ["Carry", "Jolly", "Layla", "Ricky", "Sally"]
        outline_color = sdl2.SDL_Color(255, 255, 255, 255)

        gap = int(self.width * 0.02)
        max_height = int(self.height * 0.28)
        total_width = 0
        scaled_sizes = []

        for frame_set in assets:
            base_asset = frame_set[0]
            scale = max_height / max(1, base_asset.height)
            w = int(base_asset.width * scale)
            h = int(base_asset.height * scale)
            scaled_sizes.append((frame_set, w, h))
            total_width += w

        total_width += gap * (len(assets) - 1)
        start_x = int((self.width - total_width) / 2)
        y = int((self.height - max_height) / 2)

        for idx, ((frame_set, w, h), name) in enumerate(zip(scaled_sizes, names)):
            dst = sdl2.SDL_Rect(start_x, y, w, h)

            level = self._levels[idx]
            base_alpha = 170 if level == 0 else 255
            current_index = min(self._frame_indices[idx], len(frame_set) - 1)
            prev_index = min(self._frame_prev_indices[idx], len(frame_set) - 1)
            blend_t = self._frame_fade_t[idx]

            if blend_t < 1.0 and prev_index != current_index:
                prev_alpha = int(base_alpha * (1.0 - blend_t))
                curr_alpha = int(base_alpha * blend_t)
                if prev_alpha > 0:
                    prev_frame = frame_set[prev_index]
                    sdl2.SDL_SetTextureAlphaMod(prev_frame.texture, prev_alpha)
                    sdl2.SDL_RenderCopy(renderer, prev_frame.texture, None, dst)
                    sdl2.SDL_SetTextureAlphaMod(prev_frame.texture, 255)
                if curr_alpha > 0:
                    curr_frame = frame_set[current_index]
                    sdl2.SDL_SetTextureAlphaMod(curr_frame.texture, curr_alpha)
                    sdl2.SDL_RenderCopy(renderer, curr_frame.texture, None, dst)
                    sdl2.SDL_SetTextureAlphaMod(curr_frame.texture, 255)
            else:
                frame = frame_set[current_index]
                sdl2.SDL_SetTextureAlphaMod(frame.texture, base_alpha)
                sdl2.SDL_RenderCopy(renderer, frame.texture, None, dst)
                sdl2.SDL_SetTextureAlphaMod(frame.texture, 255)
            self._draw_outline(renderer, dst, outline_color)

            name_bytes = name.encode("utf-8")
            label_w = ctypes.c_int(0)
            label_h = ctypes.c_int(0)
            sdlttf.TTF_SizeUTF8(self._label_font, name_bytes, ctypes.byref(label_w), ctypes.byref(label_h))
            label_x = dst.x + int((dst.w - label_w.value) / 2)
            label_y = dst.y - label_h.value - int(self.height * 0.02)
            render_text(renderer, self._label_font, name_bytes, self._label_color, label_x, label_y)

            number_text = str(level).encode("utf-8")
            num_w = ctypes.c_int(0)
            num_h = ctypes.c_int(0)
            sdlttf.TTF_SizeUTF8(self._label_font, number_text, ctypes.byref(num_w), ctypes.byref(num_h))
            num_x = dst.x + int((dst.w - num_w.value) / 2)
            num_y = dst.y + dst.h + int(self.height * 0.015)
            render_text(renderer, self._label_font, number_text, self._label_color, num_x, num_y)

            start_x += w + gap

    def _draw_outline(self, renderer: int, rect: sdl2.SDL_Rect, color: sdl2.SDL_Color) -> None:
        sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(renderer, color.r, color.g, color.b, color.a)

        top = sdl2.SDL_Rect(rect.x - 1, rect.y - 1, rect.w + 2, 1)
        bottom = sdl2.SDL_Rect(rect.x - 1, rect.y + rect.h, rect.w + 2, 1)
        left = sdl2.SDL_Rect(rect.x - 1, rect.y - 1, 1, rect.h + 2)
        right = sdl2.SDL_Rect(rect.x + rect.w, rect.y - 1, 1, rect.h + 2)

        sdl2.SDL_RenderFillRect(renderer, top)
        sdl2.SDL_RenderFillRect(renderer, bottom)
        sdl2.SDL_RenderFillRect(renderer, left)
        sdl2.SDL_RenderFillRect(renderer, right)

    def _get_character_rects(self) -> list[sdl2.SDL_Rect]:
        assets = [self.assets.carry, self.assets.jolly, self.assets.layla, self.assets.ricky, self.assets.sally]
        if not assets:
            return []

        gap = int(self.width * 0.02)
        max_height = int(self.height * 0.28)
        total_width = 0
        scaled_sizes = []

        for frame_set in assets:
            base_asset = frame_set[0]
            scale = max_height / max(1, base_asset.height)
            w = int(base_asset.width * scale)
            h = int(base_asset.height * scale)
            scaled_sizes.append((w, h))
            total_width += w

        total_width += gap * (len(assets) - 1)
        start_x = int((self.width - total_width) / 2)
        y = int((self.height - max_height) / 2)

        rects = []
        for w, h in scaled_sizes:
            rects.append(sdl2.SDL_Rect(start_x, y, w, h))
            start_x += w + gap

        return rects

    def _render_back_button(self, renderer: int) -> None:
        if not self._back_label:
            return

        mouse_x = ctypes.c_int(0)
        mouse_y = ctypes.c_int(0)
        sdl2.SDL_GetMouseState(ctypes.byref(mouse_x), ctypes.byref(mouse_y))

        text, bx, by, bw, bh = self._back_label
        rect = sdl2.SDL_Rect(bx, by, bw, bh)
        render_text(renderer, self.back_font, text, self._back_color, rect.x, rect.y)

    def _render_fade_overlay(self, renderer: int) -> None:
        if self._fade_alpha <= 0:
            return

        sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, self._fade_alpha)
        rect = sdl2.SDL_Rect(0, 0, self.width, self.height)
        sdl2.SDL_RenderFillRect(renderer, rect)

    def shutdown(self) -> None:
        self._video_player.shutdown()
        if self._label_font:
            sdlttf.TTF_CloseFont(self._label_font)
            self._label_font = None
