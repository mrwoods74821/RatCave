from __future__ import annotations

import math


class FlashlightController:
    """Computes flashlight beam orientation from anchor->mouse."""

    def __init__(self) -> None:
        self.mouse_x = 0
        self.mouse_y = 0
        self.beam_angle_deg = -90.0

    def update(self, mouse_x: int, mouse_y: int, anchor_x: int, anchor_y: int) -> None:
        self.mouse_x = int(mouse_x)
        self.mouse_y = int(mouse_y)

        dx = self.mouse_x - int(anchor_x)
        dy = self.mouse_y - int(anchor_y)
        if dx == 0 and dy == 0:
            return

        self.beam_angle_deg = math.degrees(math.atan2(dy, dx))
