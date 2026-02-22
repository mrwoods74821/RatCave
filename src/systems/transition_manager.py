import sdl2

class TransitionManager:
    def __init__(self, renderer: int):
        self.renderer = renderer
        self._fade_alpha = 0
        self._fade_elapsed = 0.0
        self._fade_duration = 0.0
        self._fade_type = None  # "in", "out"
        self._active = False

    def start_fade_in(self, duration: float):
        self._fade_duration = duration
        self._fade_elapsed = 0.0
        self._fade_type = "in"
        self._active = True
        self._fade_alpha = 255

    def start_fade_out(self, duration: float):
        self._fade_duration = duration
        self._fade_elapsed = 0.0
        self._fade_type = "out"
        self._active = True
        self._fade_alpha = 0

    def update(self, dt: float):
        if not self._active:
            return

        self._fade_elapsed += dt
        t = min(1.0, self._fade_elapsed / max(0.001, self._fade_duration))

        if self._fade_type == "in":
            self._fade_alpha = int((1.0 - t) * 255)
        elif self._fade_type == "out":
            self._fade_alpha = int(t * 255)

        if t >= 1.0:
            self._active = False

    def render(self, width: int, height: int):
        if self._fade_alpha <= 0:
            return

        sdl2.SDL_SetRenderDrawBlendMode(self.renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, self._fade_alpha)
        rect = sdl2.SDL_Rect(0, 0, width, height)
        sdl2.SDL_RenderFillRect(self.renderer, rect)

    @property
    def is_active(self) -> bool:
        return self._active

    @property
    def fade_alpha(self) -> int:
        return self._fade_alpha
