from __future__ import annotations

from pathlib import Path
from typing import Optional

import cv2
import sdl2
import sdl2.sdlmixer as sdlmixer


class VideoTexturePlayer:
    def __init__(self, renderer: int, video_path: Path, loop: bool = True, audio_enabled: bool = True) -> None:
        self.renderer = renderer
        self.video_path = video_path
        self.loop = loop
        self.audio_enabled = audio_enabled

        self._capture: Optional[cv2.VideoCapture] = None
        self._fps = 30.0
        self._frame_time = 1.0 / self._fps
        self._time_accumulator = 0.0

        self._texture: Optional[int] = None
        self._frame_width = 0
        self._frame_height = 0
        self._is_ready = False

        # Audio properties
        self._audio_chunk: Optional[int] = None
        self._audio_channel: int = -1
        self._audio_playing = False
        self._audio_completed = False

        self._open_capture()
        if self.audio_enabled:
            self._load_audio()

    def _load_audio(self) -> None:
        """Load audio for the video using SDL_mixer."""
        if not self.audio_enabled:
            return
        
        # SDL_mixer cannot read audio from video containers (MP4, etc.)
        # Look for a corresponding audio file extracted alongside the video
        audio_path = self._find_audio_file()
        if audio_path:
            self._audio_chunk = sdlmixer.Mix_LoadWAV(str(audio_path).encode("utf-8"))
            
        if not self._audio_chunk:
            # Audio loading failed, disable audio
            self.audio_enabled = False
            return
            
        self._audio_playing = False
        self._audio_completed = False

    def _find_audio_file(self) -> Path | None:
        """Try to find a corresponding audio file for the video."""
        video_name = self.video_path.stem
        video_dir = self.video_path.parent
        
        # Priority 1: Audio file next to the video (e.g., Ricky.mp3 next to Ricky.mp4)
        sibling_audio = video_dir / f"{video_name}.mp3"
        if sibling_audio.exists():
            return sibling_audio
        
        sibling_wav = video_dir / f"{video_name}.wav"
        if sibling_wav.exists():
            return sibling_wav
        
        # Priority 2: Look in Sounds directory
        possible_paths = [
            Path("assets/Sounds/SFX") / f"{video_name}.mp3",
            Path("assets/Sounds/SFX") / f"{video_name}.wav",
            Path("assets/Sounds") / f"{video_name}.mp3",
            Path("assets/Sounds") / f"{video_name}.wav",
        ]
        
        for audio_path in possible_paths:
            if audio_path.exists():
                return audio_path
        
        return None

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

    def play_audio(self) -> None:
        """Start playing the audio track."""
        if self.audio_enabled and self._audio_chunk and not self._audio_playing:
            self._audio_channel = sdlmixer.Mix_PlayChannel(-1, self._audio_chunk, 0)
            self._audio_playing = True
            self._audio_completed = False

    def stop_audio(self) -> None:
        """Stop the audio track."""
        if self._audio_playing:
            sdlmixer.Mix_HaltChannel(self._audio_channel)
            self._audio_playing = False
            self._audio_completed = True

    def is_audio_playing(self) -> bool:
        """Check if audio is currently playing."""
        return self._audio_playing and sdlmixer.Mix_Playing(self._audio_channel) == 1

    def is_video_completed(self) -> bool:
        """Check if the video has completed (for non-looping videos)."""
        if self.loop:
            return False
        if not self._capture:
            return True
        
        # Check if we're at the end of the video
        total_frames = self._capture.get(cv2.CAP_PROP_FRAME_COUNT)
        current_frame = self._capture.get(cv2.CAP_PROP_POS_FRAMES)
        return current_frame >= total_frames - 1

    def update(self, dt: float) -> None:
        if not self._is_ready:
            return

        # Start audio if not already playing
        if self.audio_enabled and not self._audio_playing and not self._audio_completed:
            self.play_audio()

        self._time_accumulator += dt
        while self._time_accumulator >= self._frame_time:
            self._time_accumulator -= self._frame_time
            self._read_next_frame()

        # Check if audio has completed
        if self.audio_enabled and self._audio_playing:
            if not self.is_audio_playing():
                self._audio_playing = False
                self._audio_completed = True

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

    def reset(self) -> None:
        """Reset the video to the beginning."""
        if self._capture and self._is_ready:
            self._capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
        self._time_accumulator = 0.0
        
        # Reset audio state
        if self.audio_enabled:
            self.stop_audio()
            self._audio_playing = False
            self._audio_completed = False
        
        # Read the first frame
        self._read_next_frame()

    def shutdown(self) -> None:
        self._destroy_texture()
        if self._capture:
            self._capture.release()
            self._capture = None
        
        # Clean up audio resources
        if self._audio_chunk:
            sdlmixer.Mix_FreeChunk(self._audio_chunk)
            self._audio_chunk = None
        self._audio_playing = False
        self._audio_completed = False
