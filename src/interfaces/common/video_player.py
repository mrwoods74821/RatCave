from __future__ import annotations

from pathlib import Path
from typing import Optional

import cv2
import sdl2


class VideoTexturePlayer:
    def __init__(self, renderer: int, video_path: Path, loop: bool = True) -> None:
        self.renderer = renderer
        self.video_path = video_path
        self.loop = loop

        self._capture: Optional[cv2.VideoCapture] = None
        self._fps = 30.0
        self._frame_time = 1.0 / self._fps
        self._time_accumulator = 0.0

        self._texture: Optional[int] = None
        self._frame_width = 0
        self._frame_height = 0
        self._is_ready = False

        self._open_capture()

    def _open_capture(self) -> None:
        self._capture = cv2.VideoCapture(str(self.video_path))
        if not self._capture or not self._capture.isOpened():
            self._is_ready = False
            return

        fps = self._capture.get(cv2.CAP_PROP_FPS)
        if fps and fps > 0:
            self._fps = float(fps)
        self._frame_time = 1.0 / max(1.0, self._fps)
        self._is_ready = True

        self._read_next_frame()

    def _destroy_texture(self) -> None:
        if self._texture:
            sdl2.SDL_DestroyTexture(self._texture)
            self._texture = None

    def _read_next_frame(self) -> None:
        if not self._capture or not self._is_ready:
            return

        ok, frame = self._capture.read()
        if not ok:
            if self.loop:
                self._capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, frame = self._capture.read()
            if not ok:
                return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_h, frame_w = frame_rgb.shape[:2]
        self._frame_width = frame_w
        self._frame_height = frame_h

        surface = sdl2.SDL_CreateRGBSurfaceWithFormatFrom(
            frame_rgb.ctypes.data,
            frame_w,
            frame_h,
            24,
            frame_w * 3,
            sdl2.SDL_PIXELFORMAT_RGB24,
        )
        if not surface:
            return

        self._destroy_texture()
        texture = sdl2.SDL_CreateTextureFromSurface(self.renderer, surface)
        sdl2.SDL_FreeSurface(surface)

        if texture:
            sdl2.SDL_SetTextureBlendMode(texture, sdl2.SDL_BLENDMODE_BLEND)
            self._texture = texture

    def update(self, dt: float) -> None:
        if not self._is_ready:
            return

        self._time_accumulator += dt
        while self._time_accumulator >= self._frame_time:
            self._time_accumulator -= self._frame_time
            self._read_next_frame()

    def get_frame_size(self) -> tuple[int, int]:
        return self._frame_width, self._frame_height

    def render_to_rect(self, renderer: int, dest: sdl2.SDL_Rect) -> None:
        if not self._texture or self._frame_width <= 0 or self._frame_height <= 0:
            sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255)
            sdl2.SDL_RenderFillRect(renderer, dest)
            return

        sdl2.SDL_RenderCopy(renderer, self._texture, None, dest)

    def render(self, renderer: int, width: int, height: int) -> None:
        if not self._texture or self._frame_width <= 0 or self._frame_height <= 0:
            sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255)
            sdl2.SDL_RenderClear(renderer)
            return

        dest = sdl2.SDL_Rect(0, 0, width, height)
        sdl2.SDL_RenderCopy(renderer, self._texture, None, dest)

    def shutdown(self) -> None:
        self._destroy_texture()
        if self._capture:
            self._capture.release()
            self._capture = None