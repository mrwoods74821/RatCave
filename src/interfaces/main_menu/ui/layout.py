from __future__ import annotations

import ctypes

import sdl2.sdlttf as sdlttf


def get_scaled_font_size(height: int, base_size: int, min_size: int) -> int:
    scale = height / 720.0
    return max(min_size, int(base_size * scale))


def build_main_button_layout(
    width: int,
    height: int,
    menu_font: int,
    buttons: list[tuple[str, str]],
) -> list[tuple[str, bytes, int, int, int, int]]:
    layout: list[tuple[str, bytes, int, int, int, int]] = []
    start_y = int(height * 0.44)
    spacing = int(height * 0.052)
    x_offset = int(width * 0.008)

    for idx, (button_id, label) in enumerate(buttons):
        label_bytes = label.encode("utf-8")
        text_w = ctypes.c_int(0)
        text_h = ctypes.c_int(0)
        if sdlttf.TTF_SizeUTF8(menu_font, label_bytes, ctypes.byref(text_w), ctypes.byref(text_h)) != 0:
            continue

        base_x = int((width - text_w.value) / 2) + x_offset
        base_y = start_y + (idx * spacing)
        layout.append((button_id, label_bytes, base_x, base_y, text_w.value, text_h.value))

    return layout