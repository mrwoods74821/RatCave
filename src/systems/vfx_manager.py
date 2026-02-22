import random
import sdl2

class VFXManager:
    def __init__(self, renderer: int):
        self.renderer = renderer
        self._rng = random.Random()
        self._flicker_queue: list[tuple[float, int]] = []
        self._next_flicker_in = self._rng.uniform(1.6, 4.8)
        self._flicker_time_left = 0.0
        self._flicker_alpha = 0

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

    def update(self, dt: float) -> None:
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

    def render_flicker(self, width: int, height: int) -> None:
        if self._flicker_alpha <= 0:
            return

        sdl2.SDL_SetRenderDrawBlendMode(self.renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, self._flicker_alpha)
        rect = sdl2.SDL_Rect(0, 0, width, height)
        sdl2.SDL_RenderFillRect(self.renderer, rect)

    @property
    def flicker_alpha(self) -> int:
        return self._flicker_alpha
