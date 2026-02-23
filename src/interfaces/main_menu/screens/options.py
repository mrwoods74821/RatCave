from __future__ import annotations

import ctypes

import sdl2

from src.interfaces.common.assets.asset_loader import TextureAsset
from src.interfaces.common.base_interface import BaseInterface


class MainMenuOptionsMenu(BaseInterface):
    def __init__(
        self,
        width: int,
        height: int,
        menu_font: int,
        back_font: int,
        button_color: sdl2.SDL_Color,
        button_hover_color: sdl2.SDL_Color,
        slider_track_color: sdl2.SDL_Color,
        slider_fill_color: sdl2.SDL_Color,
        slider_knob_color: sdl2.SDL_Color,
        slider_knob_asset: TextureAsset,
        initial_volume: float = 0.7,
        initial_fullscreen: bool = False,
    ) -> None:
        self.width = max(1, width)
        self.height = max(1, height)
        self.menu_font = menu_font
        self.back_font = back_font

        self.button_color = button_color
        self.button_hover_color = button_hover_color
        self.slider_track_color = slider_track_color
        self.slider_fill_color = slider_fill_color
        self.slider_knob_color = slider_knob_color
        self.slider_knob_asset = slider_knob_asset

        self.fullscreen_label: tuple[bytes, int, int, int, int] | None = None
        self.volume_label: tuple[bytes, int, int, int, int] | None = None
        self.back_label: tuple[bytes, int, int, int, int] | None = None
        self.fullscreen_box_rect = sdl2.SDL_Rect(0, 0, 0, 0)
        self.volume_track_rect = sdl2.SDL_Rect(0, 0, 0, 0)
        self._safe_left = 0
        self._safe_right = self.width

        self.fullscreen_enabled = bool(initial_fullscreen)

        self.volume = max(0.0, min(1.0, initial_volume))
        self.volume_dragging = False

        self._rebuild_layouts()

    def set_view_size(self, width: int, height: int) -> None:
        self.width = max(1, width)
        self.height = max(1, height)
        self._rebuild_layouts()

    def update_fonts(self, menu_font: int, back_font: int) -> None:
        self.menu_font = menu_font
        self.back_font = back_font
        self._rebuild_layouts()

    def _rebuild_layouts(self) -> None:
        self.fullscreen_label, self.volume_label = self._build_options_text_layout()
        self.fullscreen_box_rect, self.volume_track_rect = self._build_options_control_rects()
        self.back_label = self._build_back_label_layout()

    def _safe_bounds(self) -> tuple[int, int]:
        left = int(self.width * 0.2)
        right = int(self.width * 0.8)
        if (right - left) < 220:
            left = int(self.width * 0.16)
            right = int(self.width * 0.84)
        return left, right

    def _build_options_text_layout(self) -> tuple[tuple[bytes, int, int, int, int], tuple[bytes, int, int, int, int]]:
        import sdl2.sdlttf as sdlttf

        self._safe_left, self._safe_right = self._safe_bounds()

        start_y = int(self.height * 0.5)
        row_spacing = int(self.height * 0.085)
        x_offset = int(self.width * 0.008)

        fullscreen_bytes = b"Fullscreen"
        fullscreen_w = ctypes.c_int(0)
        fullscreen_h = ctypes.c_int(0)
        sdlttf.TTF_SizeUTF8(self.menu_font, fullscreen_bytes, ctypes.byref(fullscreen_w), ctypes.byref(fullscreen_h))
        fullscreen_x = int((self.width - fullscreen_w.value) / 2) + x_offset
        fullscreen_layout = (
            fullscreen_bytes,
            fullscreen_x,
            start_y,
            fullscreen_w.value,
            fullscreen_h.value,
        )

        volume_bytes = b"Volume"
        volume_w = ctypes.c_int(0)
        volume_h = ctypes.c_int(0)
        sdlttf.TTF_SizeUTF8(self.menu_font, volume_bytes, ctypes.byref(volume_w), ctypes.byref(volume_h))
        volume_x = int((self.width - volume_w.value) / 2) + x_offset
        volume_layout = (
            volume_bytes,
            volume_x,
            start_y + row_spacing,
            volume_w.value,
            volume_h.value,
        )
        return fullscreen_layout, volume_layout

    def _build_options_control_rects(self) -> tuple[sdl2.SDL_Rect, sdl2.SDL_Rect]:
        if not self.fullscreen_label or not self.volume_label:
            return sdl2.SDL_Rect(0, 0, 0, 0), sdl2.SDL_Rect(0, 0, 0, 0)

        _, full_x, full_y, full_w, full_h = self.fullscreen_label
        box_size = max(12, int(self.height * 0.024))
        box_gap = int(self.width * 0.012)
        box_rect = sdl2.SDL_Rect(
            full_x - box_gap - box_size,
            full_y + int((full_h - box_size) / 2),
            box_size,
            box_size,
        )

        _, _vol_x, vol_y, _vol_w, vol_h = self.volume_label
        track_h = max(6, int(self.height * 0.008))
        track_w = max(110, int(self.width * 0.16))
        track_x = int((self.width - track_w) / 2) + int(self.width * 0.008)
        track_y = vol_y + vol_h + int(self.height * 0.02)
        track_rect = sdl2.SDL_Rect(track_x, track_y, track_w, track_h)

        return box_rect, track_rect

    def _build_back_label_layout(self) -> tuple[bytes, int, int, int, int] | None:
        import sdl2.sdlttf as sdlttf

        if not self.volume_track_rect or self.volume_track_rect.w <= 0:
            return None

        back_bytes = b"Back"
        back_w = ctypes.c_int(0)
        back_h = ctypes.c_int(0)
        sdlttf.TTF_SizeUTF8(self.back_font, back_bytes, ctypes.byref(back_w), ctypes.byref(back_h))

        back_x = self.volume_track_rect.x - int(self.width * 0.03)
        back_y = self.volume_track_rect.y + self.volume_track_rect.h + int(self.height * 0.04)

        return (back_bytes, back_x, back_y, back_w.value, back_h.value)

    @staticmethod
    def _point_in_rect(x: int, y: int, rect: sdl2.SDL_Rect) -> bool:
        return x >= rect.x and x < (rect.x + rect.w) and y >= rect.y and y < (rect.y + rect.h)

    @staticmethod
    def _with_anchor(rect: sdl2.SDL_Rect, anchor_dx: int, anchor_dy: int) -> sdl2.SDL_Rect:
        return sdl2.SDL_Rect(
            rect.x + anchor_dx,
            rect.y + anchor_dy,
            rect.w,
            rect.h,
        )

    def _set_volume_from_mouse_x(self, mouse_x: int, anchor_dx: int, anchor_dy: int) -> None:
        anchored_track = self._with_anchor(self.volume_track_rect, anchor_dx, anchor_dy)
        if anchored_track.w <= 0:
            return
        t = (mouse_x - anchored_track.x) / anchored_track.w
        self.volume = max(0.0, min(1.0, t))

    def update(self, dt: float) -> None:
        return

    def handle_mouse_down(self, x: int, y: int, anchor_dx: int, anchor_dy: int) -> dict[str, object] | None:
        if self.fullscreen_label:
            _txt, fx, fy, fw, fh = self.fullscreen_label
            full_label_rect = sdl2.SDL_Rect(
                fx + anchor_dx,
                fy + anchor_dy,
                fw,
                fh,
            )
            full_box_rect = self._with_anchor(self.fullscreen_box_rect, anchor_dx, anchor_dy)
            if self._point_in_rect(x, y, full_label_rect) or self._point_in_rect(x, y, full_box_rect):
                self.fullscreen_enabled = not self.fullscreen_enabled
                return {"type": "toggle_fullscreen", "enabled": self.fullscreen_enabled}

        if self.back_label:
            _txt, bx, by, bw, bh = self.back_label
            back_rect = sdl2.SDL_Rect(
                bx + anchor_dx,
                by + anchor_dy,
                bw,
                bh,
            )
            if self._point_in_rect(x, y, back_rect):
                return {"type": "back_to_main"}

        anchored_track = self._with_anchor(self.volume_track_rect, anchor_dx, anchor_dy)
        knob_half = max(10, int(self.height * 0.016))
        knob_center_x = anchored_track.x + int(self.volume * anchored_track.w)
        knob_rect = sdl2.SDL_Rect(
            knob_center_x - knob_half,
            anchored_track.y - knob_half,
            knob_half * 2,
            anchored_track.h + (knob_half * 2),
        )
        if self._point_in_rect(x, y, anchored_track) or self._point_in_rect(x, y, knob_rect):
            self.volume_dragging = True
            self._set_volume_from_mouse_x(x, anchor_dx, anchor_dy)
            return {"type": "volume_changed", "volume": self.volume}

        return None

    def handle_mouse_motion(self, x: int, anchor_dx: int, anchor_dy: int) -> dict[str, object] | None:
        if not self.volume_dragging:
            return None
        self._set_volume_from_mouse_x(x, anchor_dx, anchor_dy)
        return {"type": "volume_changed", "volume": self.volume}

    def handle_mouse_up(self) -> None:
        self.volume_dragging = False

    def is_point_over_any_button(self, x: int, y: int, anchor_dx: int, anchor_dy: int) -> bool:
        if self.fullscreen_label:
            _txt, fx, fy, fw, fh = self.fullscreen_label
            if self._point_in_rect(
                x,
                y,
                sdl2.SDL_Rect(
                    fx + anchor_dx,
                    fy + anchor_dy,
                    fw,
                    fh,
                ),
            ):
                return True

        if self._point_in_rect(x, y, self._with_anchor(self.fullscreen_box_rect, anchor_dx, anchor_dy)):
            return True
        if self._point_in_rect(x, y, self._with_anchor(self.volume_track_rect, anchor_dx, anchor_dy)):
            return True
        if self.back_label:
            _txt, bx, by, bw, bh = self.back_label
            if self._point_in_rect(
                x,
                y,
                sdl2.SDL_Rect(
                    bx + anchor_dx,
                    by + anchor_dy,
                    bw,
                    bh,
                ),
            ):
                return True
        return False

    def render(self, renderer: int, anchor_dx: int, anchor_dy: int, render_text) -> None:
        if not self.fullscreen_label or not self.volume_label:
            return

        mouse_x = ctypes.c_int(0)
        mouse_y = ctypes.c_int(0)
        sdl2.SDL_GetMouseState(ctypes.byref(mouse_x), ctypes.byref(mouse_y))

        full_text, full_x, full_y, full_w, full_h = self.fullscreen_label
        volume_text, vol_x, vol_y, vol_w, vol_h = self.volume_label

        full_label_rect = sdl2.SDL_Rect(full_x + anchor_dx, full_y + anchor_dy, full_w, full_h)
        full_box_rect = sdl2.SDL_Rect(
            self.fullscreen_box_rect.x + anchor_dx,
            self.fullscreen_box_rect.y + anchor_dy,
            self.fullscreen_box_rect.w,
            self.fullscreen_box_rect.h,
        )

        fullscreen_hovered = self._point_in_rect(mouse_x.value, mouse_y.value, full_label_rect) or self._point_in_rect(
            mouse_x.value,
            mouse_y.value,
            full_box_rect,
        )
        fullscreen_active = fullscreen_hovered or self.fullscreen_enabled
        if fullscreen_active:
            pad = max(4, int(self.height * 0.006))
            bg_rect = sdl2.SDL_Rect(
                full_label_rect.x - pad,
                full_label_rect.y - pad,
                full_label_rect.w + (pad * 2),
                full_label_rect.h + (pad * 2),
            )
            sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
            sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255)
            sdl2.SDL_RenderFillRect(renderer, bg_rect)

        full_color = self.button_hover_color if fullscreen_active else self.button_color
        render_text(renderer, self.menu_font, full_text, full_color, full_label_rect.x, full_label_rect.y)

        volume_label_rect = sdl2.SDL_Rect(vol_x + anchor_dx, vol_y + anchor_dy, vol_w, vol_h)

        track = sdl2.SDL_Rect(
            self.volume_track_rect.x + anchor_dx,
            self.volume_track_rect.y + anchor_dy,
            self.volume_track_rect.w,
            self.volume_track_rect.h,
        )
        knob_half = max(10, int(self.height * 0.016))
        knob_h = track.h + (knob_half * 2)
        scale = knob_h / max(1, self.slider_knob_asset.height)
        knob_w = max(1, int(self.slider_knob_asset.width * scale))
        knob_x = track.x + int(self.volume * track.w)
        knob_rect = sdl2.SDL_Rect(
            knob_x - int(knob_w / 2),
            track.y - knob_half,
            knob_w,
            knob_h,
        )
        volume_active = self.volume_dragging
        if volume_active:
            pad = max(4, int(self.height * 0.006))
            bg_rect = sdl2.SDL_Rect(
                volume_label_rect.x - pad,
                volume_label_rect.y - pad,
                volume_label_rect.w + (pad * 2),
                volume_label_rect.h + (pad * 2),
            )
            sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
            sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255)
            sdl2.SDL_RenderFillRect(renderer, bg_rect)

        volume_color = self.button_hover_color if volume_active else self.button_color
        render_text(renderer, self.menu_font, volume_text, volume_color, volume_label_rect.x, volume_label_rect.y)

        sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(
            renderer,
            self.slider_track_color.r,
            self.slider_track_color.g,
            self.slider_track_color.b,
            self.slider_track_color.a,
        )
        sdl2.SDL_RenderFillRect(renderer, track)

        filled_w = max(0, min(track.w, int(track.w * self.volume)))
        if filled_w > 0:
            fill_rect = sdl2.SDL_Rect(track.x, track.y, filled_w, track.h)
            sdl2.SDL_SetRenderDrawColor(
                renderer,
                self.slider_fill_color.r,
                self.slider_fill_color.g,
                self.slider_fill_color.b,
                self.slider_fill_color.a,
            )
            sdl2.SDL_RenderFillRect(renderer, fill_rect)

        sdl2.SDL_RenderCopy(renderer, self.slider_knob_asset.texture, None, knob_rect)

        if self.back_label:
            back_text, back_x, back_y, back_w, back_h = self.back_label
            back_rect = sdl2.SDL_Rect(back_x + anchor_dx, back_y + anchor_dy, back_w, back_h)
            back_hovered = self._point_in_rect(mouse_x.value, mouse_y.value, back_rect)
            if back_hovered:
                pad = max(4, int(self.height * 0.006))
                bg_rect = sdl2.SDL_Rect(
                    back_rect.x - pad,
                    back_rect.y - pad,
                    back_rect.w + (pad * 2),
                    back_rect.h + (pad * 2),
                )
                sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
                sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255)
                sdl2.SDL_RenderFillRect(renderer, bg_rect)

            back_color = self.button_hover_color if back_hovered else self.button_color
            render_text(renderer, self.back_font, back_text, back_color, back_rect.x, back_rect.y)

    def get_volume(self) -> float:
        return self.volume