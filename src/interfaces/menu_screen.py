from __future__ import annotations

import random
from dataclasses import dataclass

import sdl2

from src.interfaces.asset_loader import TextureAsset


@dataclass
class DustParticle:
    x: float
    y: float
    speed_x: float
    speed_y: float
    base_alpha: int
    scale: float
    age: float
    lifetime: float
    fade_in: float
    fade_out: float
    respawn_delay: float
    active: bool


class MainMenuInterface:
    def __init__(
        self,
        width: int,
        height: int,
        bg_asset: TextureAsset,
    ) -> None:
        self.width = width
        self.height = height
        self.bg_asset = bg_asset

        self.startup_fade_seconds = 2.0
        self.startup_zoom_seconds = 2.0
        self.overscan_scale = 1.15
        self._rng = random.Random()

        self._flicker_queue: list[tuple[float, int]] = []
        self._next_flicker_in = self._rng.uniform(1.6, 4.8)
        self._flicker_time_left = 0.0
        self._flicker_alpha = 0

        self._elapsed = 0.0

    def _ease_out_cubic(self, t: float) -> float:
        t = max(0.0, min(1.0, t))
        return 1.0 - ((1.0 - t) ** 3)

    def _reset_dust_particle(self, p: DustParticle, initial: bool = False) -> None:
        p.x = self._rng.uniform(-40.0, self.width + 40.0)
        p.y = self._rng.uniform(-40.0, self.height + 40.0)
        p.speed_x = self._rng.uniform(-4.0, 5.0)
        p.speed_y = self._rng.uniform(0.4, 4.2)
        p.base_alpha = self._rng.randint(10, 32)
        p.scale = self._rng.uniform(0.02, 0.08)
        p.lifetime = self._rng.uniform(5.0, 17.0)
        p.fade_in = self._rng.uniform(0.08, 0.24)
        p.fade_out = self._rng.uniform(0.15, 0.35)
        p.age = self._rng.uniform(0.0, p.lifetime) if initial else 0.0
        p.respawn_delay = 0.0
        p.active = True

    def _init_dust(self, count: int) -> None:
        self._dust_particles = []
        for _ in range(count):
            p = DustParticle(
                x=0.0,
                y=0.0,
                speed_x=0.0,
                speed_y=0.0,
                base_alpha=0,
                scale=0.0,
                age=0.0,
                lifetime=1.0,
                fade_in=0.1,
                fade_out=0.2,
                respawn_delay=0.0,
                active=True,
            )
            self._reset_dust_particle(p, initial=True)
            self._dust_particles.append(p)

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

    def _update_dust(self, dt: float) -> None:
        for p in self._dust_particles:
            if not p.active:
                p.respawn_delay -= dt
                if p.respawn_delay <= 0.0:
                    self._reset_dust_particle(p)
                continue

            p.age += dt
            if p.age >= p.lifetime:
                p.active = False
                p.respawn_delay = self._rng.uniform(0.05, 1.4)
                continue

            p.x += (p.speed_x + self._rng.uniform(-1.2, 1.2)) * dt
            p.y += (p.speed_y + self._rng.uniform(-0.5, 0.8)) * dt

            if p.x < -90 or p.x > self.width + 90 or p.y < -90 or p.y > self.height + 90:
                p.active = False
                p.respawn_delay = self._rng.uniform(0.02, 0.8)

    def update(self, dt: float) -> None:
        self._elapsed += dt
        self._update_flicker(dt)

    def _render_dust(self, renderer: int) -> None:
        sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)

        for p in self._dust_particles:
            if not p.active or p.lifetime <= 0.0:
                continue

            life_t = max(0.0, min(1.0, p.age / p.lifetime))
            if life_t < p.fade_in:
                alpha_factor = life_t / max(0.001, p.fade_in)
            elif life_t > 1.0 - p.fade_out:
                alpha_factor = (1.0 - life_t) / max(0.001, p.fade_out)
            else:
                alpha_factor = 1.0

            alpha = int(max(0, min(255, p.base_alpha * alpha_factor)))
            if alpha <= 0:
                continue

            base_x = int(p.x)
            base_y = int(p.y)
            draw_w = max(1, int(self.dust_asset.width * p.scale))
            draw_h = max(1, int(self.dust_asset.height * p.scale))

            # Soft halo pass to fake blur (dust-only blur)
            blur_w = max(draw_w + 2, int(draw_w * 2.4))
            blur_h = max(draw_h + 2, int(draw_h * 2.4))
            blur_rect = sdl2.SDL_Rect(
                base_x - ((blur_w - draw_w) // 2),
                base_y - ((blur_h - draw_h) // 2),
                blur_w,
                blur_h,
            )
            blur_alpha = int(max(1, min(255, alpha * 0.35)))
            sdl2.SDL_SetTextureAlphaMod(self.dust_asset.texture, blur_alpha)
            sdl2.SDL_RenderCopy(renderer, self.dust_asset.texture, None, blur_rect)

            # Core pass, slightly brighter for readability
            rect = sdl2.SDL_Rect(base_x, base_y, draw_w, draw_h)
            core_alpha = int(max(1, min(255, alpha * 1.2)))
            sdl2.SDL_SetTextureAlphaMod(self.dust_asset.texture, core_alpha)
            sdl2.SDL_RenderCopy(renderer, self.dust_asset.texture, None, rect)

        sdl2.SDL_SetTextureAlphaMod(self.dust_asset.texture, 255)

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

        dest_x = int((self.width - draw_w) / 2)
        dest_y = int((self.height - draw_h) / 2)

        sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255)
        sdl2.SDL_RenderClear(renderer)

        dst = sdl2.SDL_Rect(dest_x, dest_y, draw_w, draw_h)
        sdl2.SDL_RenderCopy(renderer, self.bg_asset.texture, None, dst)

        self._render_flicker_overlay(renderer)
        self._render_startup_fade(renderer)
