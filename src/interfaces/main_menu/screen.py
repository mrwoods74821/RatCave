from __future__ import annotations

import ctypes
from pathlib import Path
import random

import sdl2
import sdl2.sdlttf as sdlttf

from src.interfaces.common.asset_loader import TextureAsset
from src.interfaces.main_menu.options import MainMenuOptionsMenu
from src.interfaces.main_menu.night_selection import NightSelectionMenu


class MainMenuInterface:
    def __init__(
        self,
        width: int,
        height: int,
        bg_asset: TextureAsset,
        continue_bg_asset: TextureAsset,
        button_intro_asset: TextureAsset,
        night_button_assets: list[TextureAsset],
        options_toggle_frames: list[TextureAsset],
        initial_volume: float = 0.7,
    ) -> None:
        self.width = width
        self.height = height
        self.bg_asset = bg_asset
        self.continue_bg_asset = continue_bg_asset
        self.button_intro_asset = button_intro_asset
        self.night_button_assets = night_button_assets
        self._options_toggle_frames = options_toggle_frames

        self.startup_fade_seconds = 2.0
        self.startup_zoom_seconds = 2.0
        self.overscan_scale = 1.15
        self._rng = random.Random()

        self._flicker_queue: list[tuple[float, int]] = []
        self._next_flicker_in = self._rng.uniform(1.6, 4.8)
        self._flicker_time_left = 0.0
        self._flicker_alpha = 0

        self._parallax_target_nx = 0.0
        self._parallax_target_ny = 0.0
        self._parallax_current_nx = 0.0
        self._parallax_current_ny = 0.0
        self._parallax_strength = 0.22
        self._parallax_smooth_speed = 4.0

        self._elapsed = 0.0
        self._mode = "main"

        self._main_buttons = [
            ("new_game", "New Game"),
            ("continue", "Continue"),
            ("options", "Options"),
            ("extras", "Extras"),
            ("custom_night", "Custom night"),
        ]
        self._button_color = sdl2.SDL_Color(108, 96, 80, 255)
        self._button_hover_color = sdl2.SDL_Color(141, 129, 109, 255)
        self._slider_track_color = sdl2.SDL_Color(86, 76, 62, 255)
        self._slider_fill_color = sdl2.SDL_Color(141, 129, 109, 255)
        self._slider_knob_color = sdl2.SDL_Color(172, 158, 136, 255)

        self._menu_font = self._open_menu_font(self._get_scaled_font_size())
        self._back_font = self._open_menu_font(self._get_scaled_back_font_size())

        self._main_button_layout: list[tuple[str, bytes, int, int, int, int]] = []
        self._last_text_anchor_dx = 0
        self._last_text_anchor_dy = 0

        self._options_menu = MainMenuOptionsMenu(
            width=self.width,
            height=self.height,
            menu_font=self._menu_font,
            back_font=self._back_font,
            options_toggle_frames=self._options_toggle_frames,
            button_color=self._button_color,
            button_hover_color=self._button_hover_color,
            slider_track_color=self._slider_track_color,
            slider_fill_color=self._slider_fill_color,
            slider_knob_color=self._slider_knob_color,
            initial_volume=initial_volume,
        )

        self._night_selection_menu = NightSelectionMenu(
            width=self.width,
            height=self.height,
            button_intro_asset=self.button_intro_asset,
            night_button_assets=self.night_button_assets,
        )
        self._night_selection_menu.update_fonts(self._back_font)
        self._night_selection_menu.update_colors(self._button_color, self._button_hover_color)

        self._rebuild_layouts()

    def _get_scaled_font_size(self) -> int:
        base_size = 34
        scale = self.height / 720.0
        return max(12, int(base_size * scale))

    def _get_scaled_back_font_size(self) -> int:
        base_size = 26  # Smaller base size for back button
        scale = self.height / 720.0
        return max(10, int(base_size * scale))

    def _open_menu_font(self, font_size: int) -> int:
        candidate_paths = [
            Path("C:/Windows/Fonts/cour.ttf"),
            Path("C:/Windows/Fonts/courbd.ttf"),
            Path("C:/Windows/Fonts/couri.ttf"),
            Path("C:/Windows/Fonts/courbi.ttf"),
        ]

        for candidate in candidate_paths:
            if not candidate.exists():
                continue
            font = sdlttf.TTF_OpenFont(str(candidate).encode("utf-8"), font_size)
            if font:
                return font

        raise RuntimeError("Failed to load Courier font from system fonts.")

    def set_view_size(self, width: int, height: int) -> None:
        self.width = max(1, width)
        self.height = max(1, height)

        if self._menu_font:
            sdlttf.TTF_CloseFont(self._menu_font)
        if hasattr(self, "_back_font") and self._back_font:
            sdlttf.TTF_CloseFont(self._back_font)

        self._menu_font = self._open_menu_font(self._get_scaled_font_size())
        self._back_font = self._open_menu_font(self._get_scaled_back_font_size())

        self._rebuild_layouts()
        self._options_menu.update_fonts(self._menu_font, self._back_font)
        self._options_menu.set_view_size(self.width, self.height)
        self._night_selection_menu.set_view_size(self.width, self.height)
        self._night_selection_menu.update_fonts(self._back_font)

    def _rebuild_layouts(self) -> None:
        self._main_button_layout = self._build_main_button_layout()

    def _build_main_button_layout(self) -> list[tuple[str, bytes, int, int, int, int]]:
        layout: list[tuple[str, bytes, int, int, int, int]] = []
        start_y = int(self.height * 0.44)
        spacing = int(self.height * 0.052)
        x_offset = int(self.width * 0.008)

        for idx, (button_id, label) in enumerate(self._main_buttons):
            label_bytes = label.encode("utf-8")
            text_w = ctypes.c_int(0)
            text_h = ctypes.c_int(0)
            if sdlttf.TTF_SizeUTF8(self._menu_font, label_bytes, ctypes.byref(text_w), ctypes.byref(text_h)) != 0:
                continue

            base_x = int((self.width - text_w.value) / 2) + x_offset
            base_y = start_y + (idx * spacing)
            layout.append((button_id, label_bytes, base_x, base_y, text_w.value, text_h.value))

        return layout

    def _ease_out_cubic(self, t: float) -> float:
        t = max(0.0, min(1.0, t))
        return 1.0 - ((1.0 - t) ** 3)

    def _queue_flicker_pattern(self) -> None:
        self._flicker_queue.clear()
        roll = self._rng.random()

        if roll < 0.55:
            self._flicker_queue.append((self._rng.uniform(0.05, 0.13), self._rng.randint(10, 34)))
            self._next_flicker_in = self._rng.uniform(2.0, 5.8)
            return

        if roll < 0.9:
            pulses = self._rng.randint(2, 4)
            for i in range(pulses):
                self._flicker_queue.append((self._rng.uniform(0.03, 0.09), self._rng.randint(16, 55)))
                if i < pulses - 1:
                    self._flicker_queue.append((self._rng.uniform(0.02, 0.07), 0))
            self._next_flicker_in = self._rng.uniform(1.6, 4.2)
            return

        self._flicker_queue.append((self._rng.uniform(0.09, 0.2), self._rng.randint(45, 85)))
        self._flicker_queue.append((self._rng.uniform(0.03, 0.08), 0))
        self._flicker_queue.append((self._rng.uniform(0.04, 0.1), self._rng.randint(18, 42)))
        self._next_flicker_in = self._rng.uniform(3.0, 7.0)

    def _update_flicker(self, dt: float) -> None:
        remaining = dt

        while remaining > 0.0:
            if self._flicker_time_left > 0.0:
                step = min(self._flicker_time_left, remaining)
                self._flicker_time_left -= step
                remaining -= step

                if self._flicker_time_left > 0.0:
                    return

                self._flicker_alpha = 0
                continue

            if self._flicker_queue:
                duration, alpha = self._flicker_queue.pop(0)
                self._flicker_time_left = duration
                self._flicker_alpha = alpha
                continue

            if self._next_flicker_in > remaining:
                self._next_flicker_in -= remaining
                return

            remaining -= self._next_flicker_in
            self._next_flicker_in = 0.0
            self._queue_flicker_pattern()

    def _update_parallax(self, dt: float) -> None:
        if self.width <= 0 or self.height <= 0:
            return

        mouse_x = ctypes.c_int(0)
        mouse_y = ctypes.c_int(0)
        sdl2.SDL_GetMouseState(ctypes.byref(mouse_x), ctypes.byref(mouse_y))

        target_nx = ((mouse_x.value / self.width) * 2.0) - 1.0
        target_ny = ((mouse_y.value / self.height) * 2.0) - 1.0
        self._parallax_target_nx = max(-1.0, min(1.0, target_nx))
        self._parallax_target_ny = max(-1.0, min(1.0, target_ny))

        smooth_t = min(1.0, dt * self._parallax_smooth_speed)
        self._parallax_current_nx += (self._parallax_target_nx - self._parallax_current_nx) * smooth_t
        self._parallax_current_ny += (self._parallax_target_ny - self._parallax_current_ny) * smooth_t

    def update(self, dt: float) -> None:
        self._elapsed += dt
        self._update_flicker(dt)
        self._update_parallax(dt)
        self._options_menu.update(dt)

    def _point_in_rect(self, x: int, y: int, rect: sdl2.SDL_Rect) -> bool:
        return x >= rect.x and x < (rect.x + rect.w) and y >= rect.y and y < (rect.y + rect.h)

    def get_volume(self) -> float:
        return self._options_menu.get_volume()

    def handle_mouse_down(self, x: int, y: int) -> dict[str, object] | None:
        if self._mode == "main":
            for button_id, _label_bytes, base_x, base_y, text_w, text_h in self._main_button_layout:
                rect = sdl2.SDL_Rect(
                    base_x + self._last_text_anchor_dx,
                    base_y + self._last_text_anchor_dy,
                    text_w,
                    text_h,
                )
                if not self._point_in_rect(x, y, rect):
                    continue
                if button_id == "options":
                    self._mode = "options"
                    return {"type": "open_options"}
                elif button_id == "continue":
                    self._mode = "night_selection"
                    self._night_selection_menu.active = True
                    return {"type": "open_continue"}
                return {"type": "main_button", "button": button_id}
            return None
        
        if self._mode == "night_selection":
            action = self._night_selection_menu.handle_mouse_down(
                x=x,
                y=y,
                anchor_dx=self._last_text_anchor_dx,
                anchor_dy=self._last_text_anchor_dy,
            )
            if action and action.get("type") == "back_to_main":
                self._mode = "main"
                return {"type": "back_to_main"}
            return action

        action = self._options_menu.handle_mouse_down(
            x=x,
            y=y,
            anchor_dx=self._last_text_anchor_dx,
            anchor_dy=self._last_text_anchor_dy,
        )
        if action and action.get("type") == "back_to_main":
            self._mode = "main"
            return {"type": "back_to_main"}
        return action

    def handle_mouse_motion(self, x: int, _y: int) -> dict[str, object] | None:
        return self._options_menu.handle_mouse_motion(
            x=x,
            anchor_dx=self._last_text_anchor_dx,
            anchor_dy=self._last_text_anchor_dy,
        )

    def handle_mouse_up(self, _x: int, _y: int) -> None:
        self._options_menu.handle_mouse_up()

    def is_point_over_any_button(self, x: int, y: int) -> bool:
        if self._mode == "main":
            for _button_id, _label_bytes, base_x, base_y, text_w, text_h in self._main_button_layout:
                left = base_x + self._last_text_anchor_dx
                top = base_y + self._last_text_anchor_dy
                if x >= left and x < (left + text_w) and y >= top and y < (top + text_h):
                    return True
            return False
            
        if self._mode == "night_selection":
            return False

        return self._options_menu.is_point_over_any_button(
            x=x,
            y=y,
            anchor_dx=self._last_text_anchor_dx,
            anchor_dy=self._last_text_anchor_dy,
        )

    def _render_text(self, renderer: int, font: int, text: bytes, color: sdl2.SDL_Color, x: int, y: int) -> None:
        surface = sdlttf.TTF_RenderUTF8_Blended(font, text, color)
        if not surface:
            return

        texture = sdl2.SDL_CreateTextureFromSurface(renderer, surface)
        if texture:
            w = ctypes.c_int(0)
            h = ctypes.c_int(0)
            sdlttf.TTF_SizeUTF8(font, text, ctypes.byref(w), ctypes.byref(h))
            dst = sdl2.SDL_Rect(x, y, w.value, h.value)
            sdl2.SDL_RenderCopy(renderer, texture, None, dst)
            sdl2.SDL_DestroyTexture(texture)

        sdl2.SDL_FreeSurface(surface)

    def _render_main_buttons(self, renderer: int, anchor_dx: int, anchor_dy: int) -> None:
        mouse_x = ctypes.c_int(0)
        mouse_y = ctypes.c_int(0)
        sdl2.SDL_GetMouseState(ctypes.byref(mouse_x), ctypes.byref(mouse_y))

        for _button_id, label_bytes, base_x, base_y, text_w, text_h in self._main_button_layout:
            dst = sdl2.SDL_Rect(base_x + anchor_dx, base_y + anchor_dy, text_w, text_h)
            is_hovered = self._point_in_rect(mouse_x.value, mouse_y.value, dst)
            render_color = self._button_hover_color if is_hovered else self._button_color

            surface = sdlttf.TTF_RenderUTF8_Blended(
                self._menu_font,
                label_bytes,
                render_color,
            )
            if not surface:
                continue

            texture = sdl2.SDL_CreateTextureFromSurface(renderer, surface)
            if texture:
                sdl2.SDL_RenderCopy(renderer, texture, None, dst)
                sdl2.SDL_DestroyTexture(texture)

            sdl2.SDL_FreeSurface(surface)

    def _render_options_menu(self, renderer: int, anchor_dx: int, anchor_dy: int) -> None:
        self._options_menu.render(
            renderer=renderer,
            anchor_dx=anchor_dx,
            anchor_dy=anchor_dy,
            render_text=self._render_text,
        )

    def _render_flicker_overlay(self, renderer: int) -> None:
        if self._flicker_alpha <= 0:
            return

        sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, self._flicker_alpha)
        rect = sdl2.SDL_Rect(0, 0, self.width, self.height)
        sdl2.SDL_RenderFillRect(renderer, rect)

    def _render_startup_fade(self, renderer: int) -> None:
        fade_t = min(self._elapsed / self.startup_fade_seconds, 1.0)
        if fade_t >= 1.0:
            return

        alpha = int((1.0 - fade_t) * 255)
        sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, alpha)
        full = sdl2.SDL_Rect(0, 0, self.width, self.height)
        sdl2.SDL_RenderFillRect(renderer, full)

    def render(self, renderer: int) -> None:
        fit_scale = max(self.width / self.bg_asset.width, self.height / self.bg_asset.height)
        zoom_t = min(self._elapsed / self.startup_zoom_seconds, 1.0)
        eased_zoom = self._ease_out_cubic(zoom_t)
        zoom_multiplier = 1.08 - (0.08 * eased_zoom)

        render_scale = fit_scale * self.overscan_scale * zoom_multiplier
        draw_w = int(self.bg_asset.width * render_scale)
        draw_h = int(self.bg_asset.height * render_scale)

        max_x = max(0.0, (draw_w - self.width) / 2.0)
        max_y = max(0.0, (draw_h - self.height) / 2.0)

        parallax_x = -self._parallax_current_nx * max_x * self._parallax_strength
        parallax_y = -self._parallax_current_ny * max_y * self._parallax_strength
        parallax_x = max(-max_x, min(max_x, parallax_x))
        parallax_y = max(-max_y, min(max_y, parallax_y))

        base_dest_x = int((self.width - draw_w) / 2)
        base_dest_y = int((self.height - draw_h) / 2)
        dest_x = int(base_dest_x + parallax_x)
        dest_y = int(base_dest_y + parallax_y)

        sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255)
        sdl2.SDL_RenderClear(renderer)

        dst = sdl2.SDL_Rect(dest_x, dest_y, draw_w, draw_h)

        # Draw appropriate background
        current_bg = self.continue_bg_asset if self._mode == "night_selection" else self.bg_asset
        sdl2.SDL_RenderCopy(renderer, current_bg.texture, None, dst)

        text_anchor_dx = dest_x - base_dest_x
        text_anchor_dy = dest_y - base_dest_y
        self._last_text_anchor_dx = text_anchor_dx
        self._last_text_anchor_dy = text_anchor_dy

        if self._mode == "main":
            self._render_main_buttons(renderer, text_anchor_dx, text_anchor_dy)
        elif self._mode == "night_selection":
            self._night_selection_menu.render(renderer, text_anchor_dx, text_anchor_dy)
        else:
            self._render_options_menu(renderer, text_anchor_dx, text_anchor_dy)

        self._render_flicker_overlay(renderer)
        self._render_startup_fade(renderer)

    def shutdown(self) -> None:
        if self._menu_font:
            sdlttf.TTF_CloseFont(self._menu_font)
            self._menu_font = None
        if hasattr(self, "_back_font") and self._back_font:
            sdlttf.TTF_CloseFont(self._back_font)
            self._back_font = None
