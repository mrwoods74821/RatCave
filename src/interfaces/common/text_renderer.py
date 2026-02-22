from __future__ import annotations

import ctypes

import sdl2
import sdl2.sdlttf as sdlttf


def render_text(renderer: int, font: int, text: bytes, color: sdl2.SDL_Color, x: int, y: int) -> None:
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