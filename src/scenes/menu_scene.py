from __future__ import annotations

import random
from pathlib import Path
from typing import Optional, TYPE_CHECKING

import sdl2

from src.core.scene_manager import BaseScene
from src.interfaces.common.assets.asset_loader import AssetLoader
from src.interfaces.common.assets.asset_paths import get_interface_asset_paths
from src.interfaces.loading.warning_screen import WarningScreenInterface
from src.interfaces.main_menu.screen import MainMenuInterface

if TYPE_CHECKING:
    from src.core.scene_manager import SceneManager


class MenuScene(BaseScene):
    def __init__(self, manager: SceneManager, renderer: int, window: int, project_root: Path) -> None:
        super().__init__(manager)
        self.renderer = renderer
        self.window = window
        self.project_root = project_root

        self.asset_loader = AssetLoader(self.renderer)
        self.paths = get_interface_asset_paths(self.project_root)
        self.menu_interface: Optional[MainMenuInterface] = None

        self.fade_in_seconds = 2.4
        self.menu_intro_elapsed = 0.0
        self.music_started = False
        self._music_fade_seconds = 1.0
        self._pending_music_path: Optional[Path] = None
        self._pending_music_timer = 0.0
        self._current_music_path: Optional[Path] = None
        self._last_menu_mode: Optional[str] = None
        self._returning_from_custom_night = False

        self.quitting = False
        self.quit_fade_elapsed = 0.0
        self.quit_fade_duration = 1.0

    def enter(self) -> None:
        self._load_assets()
        self._initialize_ui()
        self._load_audio()

    def _load_assets(self) -> None:
        warning_screen = WarningScreenInterface(
            renderer=self.renderer,
            window_w=self.manager.game.width,
            window_h=self.manager.game.height,
            loader=self.asset_loader,
            warning_path=self.paths.warning,
        )
        warning_screen.show_and_load(
            load_steps=[
                ("menu_background", self.paths.menu_background),
                ("continue_background", self.paths.continue_background),
                ("button_intro", self.paths.button_intro),
                ("custom_carry_1", self.paths.custom_night_images[0]),
                ("custom_carry_2", self.paths.custom_night_images[1]),
                ("custom_carry_3", self.paths.custom_night_images[2]),
                ("custom_jolly_1", self.paths.custom_night_images[3]),
                ("custom_jolly_2", self.paths.custom_night_images[4]),
                ("custom_jolly_3", self.paths.custom_night_images[5]),
                ("custom_layla_1", self.paths.custom_night_images[6]),
                ("custom_layla_2", self.paths.custom_night_images[7]),
                ("custom_layla_3", self.paths.custom_night_images[8]),
                ("custom_ricky_1", self.paths.custom_night_images[9]),
                ("custom_ricky_2", self.paths.custom_night_images[10]),
                ("custom_ricky_3", self.paths.custom_night_images[11]),
                ("custom_sally_1", self.paths.custom_night_images[12]),
                ("custom_sally_2", self.paths.custom_night_images[13]),
                ("custom_sally_3", self.paths.custom_night_images[14]),
            ],
            warning_seconds=10.0,
            fade_in_seconds=1.1,
            fade_out_seconds=1.1,
        )

        self.option_toggle_assets = self.asset_loader.load_textures("options_toggle", self.paths.options_toggle_frames)
        self.night_button_assets = self.asset_loader.load_textures("button_night", self.paths.night_buttons)
        self.custom_night_assets = [
            [
                self.asset_loader.get("custom_carry_1"),
                self.asset_loader.get("custom_carry_2"),
                self.asset_loader.get("custom_carry_3"),
            ],
            [
                self.asset_loader.get("custom_jolly_1"),
                self.asset_loader.get("custom_jolly_2"),
                self.asset_loader.get("custom_jolly_3"),
            ],
            [
                self.asset_loader.get("custom_layla_1"),
                self.asset_loader.get("custom_layla_2"),
                self.asset_loader.get("custom_layla_3"),
            ],
            [
                self.asset_loader.get("custom_ricky_1"),
                self.asset_loader.get("custom_ricky_2"),
                self.asset_loader.get("custom_ricky_3"),
            ],
            [
                self.asset_loader.get("custom_sally_1"),
                self.asset_loader.get("custom_sally_2"),
                self.asset_loader.get("custom_sally_3"),
            ],
        ]

    def _initialize_ui(self) -> None:
        self.menu_interface = MainMenuInterface(
            renderer=self.renderer,
            width=self.manager.game.width,
            height=self.manager.game.height,
            bg_asset=self.asset_loader.get("menu_background"),
            continue_bg_asset=self.asset_loader.get("continue_background"),
            button_intro_asset=self.asset_loader.get("button_intro"),
            night_button_assets=self.night_button_assets,
            options_toggle_frames=self.option_toggle_assets,
            custom_night_assets=self.custom_night_assets,
            custom_night_video=self.paths.custom_night_video,
            initial_volume=self.manager.game.audio.master_volume,
        )
        self._last_menu_mode = self.menu_interface.get_mode()

    def _load_audio(self) -> None:
        audio = self.manager.game.audio
        audio.load_music(self.paths.menu_music)
        self._current_music_path = self.paths.menu_music
        audio.load_sfx("click", self.paths.menu_click_sfx)
        for i, open_sfx_path in enumerate(self.paths.options_open_sfx):
            audio.load_sfx(f"options_open_{i}", open_sfx_path)

        self.options_open_sfx_count = len(self.paths.options_open_sfx)

    def _start_music_transition(self, path: Path) -> None:
        if self._pending_music_path is not None:
            return

        audio = self.manager.game.audio
        is_playing = audio.is_music_playing()

        if self._current_music_path == path and is_playing:
            self.music_started = True
            return

        fade_ms = int(self._music_fade_seconds * 1000)
        if is_playing:
            audio.fade_out_music(fade_ms)
            self._pending_music_path = path
            self._pending_music_timer = self._music_fade_seconds
        else:
            audio.load_music(path)
            audio.play_music_fade(fade_ms)
            self.music_started = True
            self._current_music_path = path

    def _update_music_transition(self, dt: float) -> None:
        if self._pending_music_path is None:
            return

        self._pending_music_timer -= dt
        if self._pending_music_timer > 0:
            return

        path = self._pending_music_path
        self._pending_music_path = None
        self.manager.game.audio.load_music(path)
        self.manager.game.audio.play_music_fade(int(self._music_fade_seconds * 1000))
        self.music_started = True
        self._current_music_path = path

    def _sync_menu_mode_music(self) -> None:
        if not self.menu_interface:
            return

        current_mode = self.menu_interface.get_mode()
        if self._pending_music_path is not None:
            self._last_menu_mode = current_mode
            return

        if self.menu_interface.is_transitioning_to_custom_night():
            self._last_menu_mode = current_mode
            return

        if self.menu_interface.is_custom_night_exiting():
            self._last_menu_mode = current_mode
            return

        if current_mode == "custom_night":
            if self._current_music_path != self.paths.custom_night_music or not self.manager.game.audio.is_music_playing():
                self._start_music_transition(self.paths.custom_night_music)
        else:
            if self._current_music_path != self.paths.menu_music or not self.manager.game.audio.is_music_playing():
                self._start_music_transition(self.paths.menu_music)

        if self._last_menu_mode == "custom_night" and current_mode == "main":
            self.menu_intro_elapsed = 0.0

        self._last_menu_mode = current_mode

    def handle_event(self, event: sdl2.SDL_Event) -> None:
        if not self.menu_interface or self.quitting:
            return

        if event.type == sdl2.SDL_MOUSEBUTTONDOWN and event.button.button == sdl2.SDL_BUTTON_LEFT:
            self._handle_mouse_click(event.button.x, event.button.y)
        elif event.type == sdl2.SDL_MOUSEMOTION:
            self._handle_mouse_motion(event.motion.x, event.motion.y)
        elif event.type == sdl2.SDL_MOUSEBUTTONUP and event.button.button == sdl2.SDL_BUTTON_LEFT:
            self.menu_interface.handle_mouse_up(event.button.x, event.button.y)
        elif event.type == sdl2.SDL_KEYDOWN:
            if event.key.keysym.sym == sdl2.SDLK_ESCAPE:
                self.quitting = True

    def _handle_mouse_click(self, x: int, y: int) -> None:
        action = self.menu_interface.handle_mouse_down(x, y)
        if action:
            self._dispatch_ui_action(action)

    def _handle_mouse_motion(self, x: int, y: int) -> None:
        action = self.menu_interface.handle_mouse_motion(x, y)
        if action:
            self._dispatch_ui_action(action)

    def _dispatch_ui_action(self, action: dict) -> None:
        action_type = action.get("type")
        if not action_type:
            return

        handlers = {
            "toggle_fullscreen": self._on_toggle_fullscreen,
            "open_options": self._on_ui_nav,
            "back_to_main": self._on_ui_nav,
            "open_continue": self._on_ui_nav,
            "nav_click": self._on_ui_nav,
            "open_custom_night": self._on_custom_night_open,
            "custom_night_back": self._on_custom_night_back,
            "volume_changed": self._on_volume_changed,
            "quit_game": self._on_quit,
        }

        handler = handlers.get(action_type)
        if handler:
            handler(action)

    def _on_toggle_fullscreen(self, action: dict) -> None:
        self.manager.game.audio.play_sfx("click")
        enabled = bool(action.get("enabled"))
        if enabled:
            self.manager.game.apply_fullscreen()
        else:
            self.manager.game.apply_windowed()
        self.menu_interface.set_view_size(self.manager.game.width, self.manager.game.height)

    def _on_ui_nav(self, _action: dict) -> None:
        if self.options_open_sfx_count > 0:
            idx = random.randint(0, self.options_open_sfx_count - 1)
            self.manager.game.audio.play_sfx(f"options_open_{idx}")

    def _on_custom_night_open(self, _action: dict) -> None:
        self._on_ui_nav(_action)
        self._start_music_transition(self.paths.custom_night_music)

    def _on_custom_night_back(self, _action: dict) -> None:
        self._returning_from_custom_night = True
        self._start_music_transition(self.paths.menu_music)

    def _on_volume_changed(self, action: dict) -> None:
        self.manager.game.audio.set_master_volume(float(action.get("volume", 0.7)))

    def _on_quit(self, _action: dict) -> None:
        self.quitting = True

    def update(self, dt: float) -> None:
        if self.quitting:
            self.quit_fade_elapsed += dt
            if self.quit_fade_elapsed >= self.quit_fade_duration:
                self.manager.game.stop()
            return

        self._update_music_transition(dt)

        if self.menu_interface:
            self.menu_interface.update(dt)
            if self._returning_from_custom_night and self.menu_interface.get_mode() == "main":
                self.menu_intro_elapsed = 0.0
                self._returning_from_custom_night = False
            self._sync_menu_mode_music()

        self.menu_intro_elapsed += dt

        music_start_early_seconds = 0.5
        music_start_time = max(0.0, self.fade_in_seconds - music_start_early_seconds)

        if self.menu_intro_elapsed >= music_start_time and not self.music_started:
            self._start_music_transition(self.paths.menu_music)

    def render(self) -> None:
        if not self.menu_interface:
            return

        self.menu_interface.render(self.renderer)

        fade_t = min(1.0, self.menu_intro_elapsed / max(0.001, self.fade_in_seconds))
        fade_alpha = int((1.0 - fade_t) * 255)
        if fade_alpha > 0:
            sdl2.SDL_SetRenderDrawBlendMode(self.renderer, sdl2.SDL_BLENDMODE_BLEND)
            sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, fade_alpha)
            rect = sdl2.SDL_Rect(0, 0, self.manager.game.width, self.manager.game.height)
            sdl2.SDL_RenderFillRect(self.renderer, rect)

        if self.quitting:
            fade_t = min(1.0, self.quit_fade_elapsed / self.quit_fade_duration)
            fade_alpha = int(fade_t * 255)
            if fade_alpha > 0:
                sdl2.SDL_SetRenderDrawBlendMode(self.renderer, sdl2.SDL_BLENDMODE_BLEND)
                sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, fade_alpha)
                rect = sdl2.SDL_Rect(0, 0, self.manager.game.width, self.manager.game.height)
                sdl2.SDL_RenderFillRect(self.renderer, rect)

    def exit(self) -> None:
        self.manager.game.audio.stop_music()
        if self.menu_interface:
            self.menu_interface.shutdown()
        self.asset_loader.destroy_all()