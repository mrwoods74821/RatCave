from __future__ import annotations

import ctypes
import random

import sdl2

from src.interfaces.asset_loader import TextureAsset


class MainMenuInterface:
    def __init__(
        self,
        width: int,
        height: int,
        bg_asset: TextureAsset,
        button_hover_asset: TextureAsset,
    ) -> None:
        self.width = width
        self.height = height
        self.bg_asset = bg_asset
        self.button_hover_asset = button_hover_asset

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

        self._button_labels = [
            "New Game",
            "Continue",
            "Options",
            "Extras",
            "Custom night",
        ]
        self._button_layout = self._build_button_layout()
        self._hover_alpha = 120

    def _build_button_layout(self) -> list[sdl2.SDL_Rect]:
        layout: list[sdl2.SDL_Rect] = []
        start_y = int(self.height * 0.46)
        spacing = int(self.height * 0.048)

        regular_button_width = int(self.width * 0.18)
        fifth_button_width = int(self.width * 0.23)
        button_height = max(12, int(self.height * 0.02))

        for idx, _label in enumerate(self._button_labels):
            button_y = start_y + (idx * spacing)
            button_width = fifth_button_width if idx == 4 else regular_button_width
            button_x = int((self.width - button_width) / 2)
            layout.append(sdl2.SDL_Rect(button_x, button_y, button_width, button_height))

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

    def _render_menu_buttons(self, renderer: int, anchor_dx: int, anchor_dy: int) -> None:
        mouse_x = ctypes.c_int(0)
        mouse_y = ctypes.c_int(0)
        sdl2.SDL_GetMouseState(ctypes.byref(mouse_x), ctypes.byref(mouse_y))

        sdl2.SDL_SetTextureAlphaMod(self.button_hover_asset.texture, self._hover_alpha)

        for base_rect in self._button_layout:
            dst = sdl2.SDL_Rect(
                base_rect.x + anchor_dx,
                base_rect.y + anchor_dy,
                base_rect.w,
                base_rect.h,
            )

            is_hovered = (
                mouse_x.value >= dst.x
                and mouse_x.value < (dst.x + dst.w)
                and mouse_y.value >= dst.y
                and mouse_y.value < (dst.y + dst.h)
            )
            if not is_hovered:
                continue

            sdl2.SDL_RenderCopy(renderer, self.button_hover_asset.texture, None, dst)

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

        dest_x = int((self.width - draw_w) / 2 + parallax_x)
        dest_y = int((self.height - draw_h) / 2 + parallax_y)

        sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255)
        sdl2.SDL_RenderClear(renderer)

        dst = sdl2.SDL_Rect(dest_x, dest_y, draw_w, draw_h)
        sdl2.SDL_RenderCopy(renderer, self.bg_asset.texture, None, dst)

        self._render_menu_buttons(renderer, int(parallax_x), int(parallax_y))
        self._render_flicker_overlay(renderer)
        self._render_startup_fade(renderer)

    def shutdown(self) -> None:
        return
