from __future__ import annotations

import random

import sdl2


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - ((1.0 - t) ** 3)


class FlickerEffect:
    def __init__(self, rng: random.Random | None = None) -> None:
        self._rng = rng or random.Random()
        self._queue: list[tuple[float, int]] = []
        self._next_in = self._rng.uniform(1.6, 4.8)
        self._time_left = 0.0
        self._alpha = 0

    @property
    def alpha(self) -> int:
        return self._alpha

    def _queue_pattern(self) -> None:
        self._queue.clear()
        roll = self._rng.random()

        if roll < 0.55:
            self._queue.append((self._rng.uniform(0.05, 0.13), self._rng.randint(10, 34)))
            self._next_in = self._rng.uniform(2.0, 5.8)
            return

        if roll < 0.9:
            pulses = self._rng.randint(2, 4)
            for i in range(pulses):
                self._queue.append((self._rng.uniform(0.03, 0.09), self._rng.randint(16, 55)))
                if i < pulses - 1:
                    self._queue.append((self._rng.uniform(0.02, 0.07), 0))
            self._next_in = self._rng.uniform(1.6, 4.2)
            return

        self._queue.append((self._rng.uniform(0.09, 0.2), self._rng.randint(45, 85)))
        self._queue.append((self._rng.uniform(0.03, 0.08), 0))
        self._queue.append((self._rng.uniform(0.04, 0.1), self._rng.randint(18, 42)))
        self._next_in = self._rng.uniform(3.0, 7.0)

    def update(self, dt: float) -> None:
        remaining = dt

        while remaining > 0.0:
            if self._time_left > 0.0:
                step = min(self._time_left, remaining)
                self._time_left -= step
                remaining -= step

                if self._time_left > 0.0:
                    return

                self._alpha = 0
                continue

            if self._queue:
                duration, alpha = self._queue.pop(0)
                self._time_left = duration
                self._alpha = alpha
                continue

            if self._next_in > remaining:
                self._next_in -= remaining
                return

            remaining -= self._next_in
            self._next_in = 0.0
            self._queue_pattern()


class ParallaxEffect:
    def __init__(self, strength: float = 0.22, smooth_speed: float = 4.0) -> None:
        self._target_nx = 0.0
        self._target_ny = 0.0
        self._current_nx = 0.0
        self._current_ny = 0.0
        self._strength = strength
        self._smooth_speed = smooth_speed

    def update(self, dt: float, width: int, height: int) -> None:
        if width <= 0 or height <= 0:
            return

        mouse_x = sdl2.SDL_GetMouseState(None, None)
        if isinstance(mouse_x, tuple):
            x, y = mouse_x
        else:
            import ctypes

            x_ref = ctypes.c_int(0)
            y_ref = ctypes.c_int(0)
            sdl2.SDL_GetMouseState(ctypes.byref(x_ref), ctypes.byref(y_ref))
            x = x_ref.value
            y = y_ref.value

        target_nx = ((x / width) * 2.0) - 1.0
        target_ny = ((y / height) * 2.0) - 1.0
        self._target_nx = max(-1.0, min(1.0, target_nx))
        self._target_ny = max(-1.0, min(1.0, target_ny))

        smooth_t = min(1.0, dt * self._smooth_speed)
        self._current_nx += (self._target_nx - self._current_nx) * smooth_t
        self._current_ny += (self._target_ny - self._current_ny) * smooth_t

    def offset(self, max_x: float, max_y: float) -> tuple[float, float]:
        parallax_x = -self._current_nx * max_x * self._strength
        parallax_y = -self._current_ny * max_y * self._strength
        parallax_x = max(-max_x, min(max_x, parallax_x))
        parallax_y = max(-max_y, min(max_y, parallax_y))
        return parallax_x, parallax_y