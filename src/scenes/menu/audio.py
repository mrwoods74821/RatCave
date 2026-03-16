from __future__ import annotations

from pathlib import Path
from typing import Optional


class MenuAudioController:
    def __init__(self, audio, paths, fade_seconds: float = 1.0) -> None:
        self._audio = audio
        self._paths = paths
        self._fade_seconds = fade_seconds
        self._pending_music_path: Optional[Path] = None
        self._pending_music_timer = 0.0
        self._current_music_path: Optional[Path] = None
        self.music_started = False
        self._last_menu_mode: Optional[str] = None

    def load_audio(self) -> int:
        self._audio.load_music(self._paths.audio.menu_music)
        self._current_music_path = self._paths.audio.menu_music
        self._audio.load_sfx("click", self._paths.audio.menu_click_sfx)
        for i, open_sfx_path in enumerate(self._paths.audio.options_open_sfx):
            self._audio.load_sfx(f"options_open_{i}", open_sfx_path)
        return len(self._paths.audio.options_open_sfx)

    def start_music_transition(self, path: Path) -> None:
        if self._pending_music_path is not None:
            return

        is_playing = self._audio.is_music_playing()

        if self._current_music_path == path and is_playing:
            self.music_started = True
            return

        fade_ms = int(self._fade_seconds * 1000)
        if is_playing:
            self._audio.fade_out_music(fade_ms)
            self._pending_music_path = path
            self._pending_music_timer = self._fade_seconds
        else:
            self._audio.load_music(path)
            self._audio.play_music_fade(fade_ms)
            self.music_started = True
            self._current_music_path = path

    def fade_out_current(self) -> None:
        if self._audio.is_music_playing():
            self._audio.fade_out_music(int(self._fade_seconds * 1000))
        self._pending_music_path = None
        self._pending_music_timer = 0.0

    def update_transition(self, dt: float) -> None:
        if self._pending_music_path is None:
            return

        self._pending_music_timer -= dt
        if self._pending_music_timer > 0:
            return

        path = self._pending_music_path
        self._pending_music_path = None
        self._audio.load_music(path)
        self._audio.play_music_fade(int(self._fade_seconds * 1000))
        self.music_started = True
        self._current_music_path = path

    def sync_menu_mode_music(self, menu_interface) -> bool:
        current_mode = menu_interface.get_mode()
        if self._pending_music_path is not None:
            if current_mode == "jumpscares":
                self.fade_out_current()
            self._last_menu_mode = current_mode
            return False

        if menu_interface.is_transitioning_to_custom_night():
            self._last_menu_mode = current_mode
            return False

        if menu_interface.is_custom_night_exiting():
            self._last_menu_mode = current_mode
            return False

        if menu_interface.is_transitioning_to_extras():
            self._last_menu_mode = current_mode
            return False

        if menu_interface.is_extras_exiting():
            self._last_menu_mode = current_mode
            return False

        if menu_interface.is_transitioning_to_jumpscares():
            self._last_menu_mode = current_mode
            return False

        if current_mode == "jumpscares":
            if self._audio.is_music_playing():
                self.fade_out_current()
            self.music_started = False
        elif current_mode == "custom_night":
            if self._current_music_path != self._paths.audio.custom_night_music or not self._audio.is_music_playing():
                self.start_music_transition(self._paths.audio.custom_night_music)
        elif current_mode == "extras":
            if not menu_interface.is_extras_fade_in_complete():
                self._last_menu_mode = current_mode
                return False
            if self._current_music_path != self._paths.audio.extras_music or not self._audio.is_music_playing():
                self.start_music_transition(self._paths.audio.extras_music)
        else:
            if self._current_music_path != self._paths.audio.menu_music or not self._audio.is_music_playing():
                self.start_music_transition(self._paths.audio.menu_music)

        reset_intro = self._last_menu_mode == "custom_night" and current_mode == "main"
        self._last_menu_mode = current_mode
        return reset_intro

    def stop_music(self) -> None:
        self._audio.stop_music()