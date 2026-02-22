from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

import sdl2.sdlmixer as sdlmixer


class AudioManager:
    def __init__(self) -> None:
        self._master_volume: float = 1.0
        self._music: Optional[int] = None
        self._sfx: Dict[str, int] = {}

    def set_master_volume(self, volume: float) -> None:
        self._master_volume = max(0.0, min(1.0, volume))
        sdl_volume = int(round(self._master_volume * sdlmixer.MIX_MAX_VOLUME))
        sdlmixer.Mix_VolumeMusic(sdl_volume)
        sdlmixer.Mix_Volume(-1, sdl_volume)

    @property
    def master_volume(self) -> float:
        return self._master_volume

    def load_music(self, path: Path) -> bool:
        self.stop_music()
        self._music = sdlmixer.Mix_LoadMUS(str(path).encode("utf-8"))
        return self._music is not None

    def play_music(self, loops: int = -1) -> None:
        if self._music:
            sdlmixer.Mix_PlayMusic(self._music, loops)

    def play_music_fade(self, ms: int, loops: int = -1) -> None:
        if self._music:
            sdlmixer.Mix_FadeInMusic(self._music, loops, max(0, ms))

    def fade_out_music(self, ms: int) -> None:
        sdlmixer.Mix_FadeOutMusic(max(0, ms))

    def is_music_playing(self) -> bool:
        return sdlmixer.Mix_PlayingMusic() == 1

    def stop_music(self) -> None:
        sdlmixer.Mix_HaltMusic()
        if self._music:
            sdlmixer.Mix_FreeMusic(self._music)
            self._music = None

    def load_sfx(self, name: str, path: Path) -> bool:
        chunk = sdlmixer.Mix_LoadWAV(str(path).encode("utf-8"))
        if chunk:
            if name in self._sfx:
                sdlmixer.Mix_FreeChunk(self._sfx[name])
            self._sfx[name] = chunk
            return True
        return False

    def play_sfx(self, name: str) -> None:
        if name in self._sfx:
            sdlmixer.Mix_PlayChannel(-1, self._sfx[name], 0)

    def cleanup(self) -> None:
        self.stop_music()
        for chunk in self._sfx.values():
            sdlmixer.Mix_FreeChunk(chunk)
        self._sfx.clear()
