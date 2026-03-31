from __future__ import annotations


class MouseParallaxController:
    """Smooth horizontal parallax controller driven by mouse X position."""

    def __init__(
        self,
        max_offset_ratio: float = 0.18,
        smoothing_speed: float = 4.2,
    ) -> None:
        self.max_offset_ratio = max(0.02, min(0.45, max_offset_ratio))
        self.smoothing_speed = max(0.1, smoothing_speed)
        self._current = 0.0
        self._target = 0.0

    @property
    def offset(self) -> float:
        """Smoothed horizontal offset in range [-1.0, 1.0]."""
        return self._current

    @property
    def max_offset(self) -> float:
        """Maximum normalized render offset ratio [0.0, 1.0]."""
        return self.max_offset_ratio

    def reset(self) -> None:
        self._current = 0.0
        self._target = 0.0

    def update(self, dt: float, mouse_x: int, view_width: int) -> float:
        width = max(1, int(view_width))
        x = max(0, min(width, int(mouse_x)))

        # Map mouse to [-1, 1] with center at 0.
        self._target = ((x / width) * 2.0) - 1.0

        # Exponential smoothing for controlled motion.
        factor = min(1.0, max(0.0, dt * self.smoothing_speed))
        self._current += (self._target - self._current) * factor
        self._current = max(-1.0, min(1.0, self._current))
        return self._current
