from __future__ import annotations

import random
from pathlib import Path
from typing import Optional, TYPE_CHECKING

import sdl2

from src.scenes.base import BaseScene
from src.scenes.menu.assets import load_menu_assets
from src.scenes.menu.audio import MenuAudioController
from src.interfaces.common.assets.asset_loader import AssetLoader
from src.interfaces.common.assets.asset_paths import get_interface_asset_paths
from src.interfaces.main_menu.screens.screen import MainMenuInterface
from src.scenes.loading_scene import LoadingScene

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
        self.menu_audio = MenuAudioController(self.manager.game.audio, self.paths, fade_seconds=1.0)

        self.fade_in_seconds = 2.4
        self.menu_intro_elapsed = 0.0
        self._returning_from_custom_night = False

        self.quitting = False
        self.quit_fade_elapsed = 0.0
        self.quit_fade_duration = 1.0
        self._new_game_requested = False

    def enter(self) -> None:
        self._load_assets()
        self._initialize_ui()
        self._load_audio()

    def _load_assets(self) -> None:
        assets = load_menu_assets(
            renderer=self.renderer,
            window_w=self.manager.game.width,
            window_h=self.manager.game.height,
            loader=self.asset_loader,
            paths=self.paths,
        )
        self.night_button_assets = assets.night_button_assets
        self.custom_night_assets = assets.custom_night_assets
        self.extras_ricky_frames = assets.extras_ricky_frames
        self.extras_jolly_frames = assets.extras_jolly_frames
        self.extras_carry_frames = assets.extras_carry_frames
        self.extras_sally_frames = assets.extras_sally_frames
        self.extras_layla_frames = assets.extras_layla_frames

    def _initialize_ui(self) -> None:
        self.menu_interface = MainMenuInterface(
            renderer=self.renderer,
            width=self.manager.game.width,
            height=self.manager.game.height,
            bg_asset=self.asset_loader.get("menu_background"),
            continue_bg_asset=self.asset_loader.get("continue_background"),
            button_intro_asset=self.asset_loader.get("button_intro"),
            night_button_assets=self.night_button_assets,
            options_slider_asset=self.asset_loader.get("options_slider"),
            custom_night_assets=self.custom_night_assets,
            custom_night_video=self.paths.custom_night.custom_night_video,
            extras_video=self.paths.extras.extras_menu_video,
            extras_ricky_frames=self.extras_ricky_frames,
            extras_jolly_frames=self.extras_jolly_frames,
            extras_carry_frames=self.extras_carry_frames,
            extras_sally_frames=self.extras_sally_frames,
            extras_layla_frames=self.extras_layla_frames,
            jumpscare_videos=list(self.paths.extras.jumpscare_videos),
            initial_volume=self.manager.game.audio.master_volume,
            initial_fullscreen=self.manager.game.fullscreen_enabled,
        )
        self._last_menu_mode = self.menu_interface.get_mode()

    def _load_audio(self) -> None:
        self.options_open_sfx_count = self.menu_audio.load_audio()

    def _sync_menu_mode_music(self) -> None:
        if not self.menu_interface:
            return

        reset_intro = self.menu_audio.sync_menu_mode_music(self.menu_interface)
        if reset_intro:
            self.menu_intro_elapsed = 0.0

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
            "open_extras": self._on_extras_open,
            "extras_back": self._on_extras_back,
            "open_jumpscares": self._on_ui_nav,
            "jumpscares_back": self._on_ui_nav,
            "volume_changed": self._on_volume_changed,
            "start_new_game": self._on_start_new_game,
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
        self.menu_audio.start_music_transition(self.paths.audio.custom_night_music)

    def _on_custom_night_back(self, _action: dict) -> None:
        self._returning_from_custom_night = True
        self.menu_audio.start_music_transition(self.paths.audio.menu_music)

    def _on_extras_open(self, _action: dict) -> None:
        self._on_ui_nav(_action)
        self.menu_audio.fade_out_current()

    def _on_extras_back(self, _action: dict) -> None:
        self.menu_audio.start_music_transition(self.paths.audio.menu_music)

    def _on_volume_changed(self, action: dict) -> None:
        self.manager.game.audio.set_master_volume(float(action.get("volume", 0.7)))

    def _on_quit(self, _action: dict) -> None:
        self.quitting = True

    def _on_start_new_game(self, _action: dict) -> None:
        self._new_game_requested = True

    def update(self, dt: float) -> None:
        if self.quitting:
            self.quit_fade_elapsed += dt
            if self.quit_fade_elapsed >= self.quit_fade_duration:
                self.manager.game.stop()
            return

        self.menu_audio.update_transition(dt)

        if self.menu_interface:
            self.menu_interface.update(dt)
            if self._returning_from_custom_night and self.menu_interface.get_mode() == "main":
                self.menu_intro_elapsed = 0.0
                self._returning_from_custom_night = False
            self._sync_menu_mode_music()

            if self._new_game_requested and self.menu_interface.is_new_game_transition_complete():
                loading_scene = self.manager.get_scene("loading")
                if isinstance(loading_scene, LoadingScene):
                    loading_scene.set_load_steps([])
                self.manager.change("loading")
                return

        self.menu_intro_elapsed += dt

        music_start_early_seconds = 0.5
        music_start_time = max(0.0, self.fade_in_seconds - music_start_early_seconds)

        if self.menu_intro_elapsed >= music_start_time and not self.menu_audio.music_started:
            self.menu_audio.start_music_transition(self.paths.audio.menu_music)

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
        self.menu_audio.stop_music()
        if self.menu_interface:
            self.menu_interface.shutdown()
        self.asset_loader.destroy_all()
