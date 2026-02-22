<<<<<<< HEAD
﻿from __future__ import annotations

import random
from pathlib import Path
from typing import Optional, TYPE_CHECKING

import sdl2

from src.core.scene_manager import BaseScene
<<<<<<< HEAD
from src.systems.transition_manager import TransitionManager
=======
>>>>>>> parent of ab4842a (More organization)

if TYPE_CHECKING:
    from src.core.scene_manager import SceneManager
from src.interfaces.common.asset_loader import AssetLoader
from src.interfaces.common.asset_paths import get_interface_asset_paths
from src.interfaces.loading.warning_screen import WarningScreenInterface
from src.interfaces.main_menu.screen import MainMenuInterface
<<<<<<< HEAD
=======

>>>>>>> parent of ab4842a (More organization)
=======
﻿from src.systems.transition_manager import TransitionManager
>>>>>>> parent of 5c525bd (Inputs restored)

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
            ],
            warning_seconds=10.0,
            fade_in_seconds=1.1,
            fade_out_seconds=1.1,
        )

        self.option_toggle_assets = self.asset_loader.load_textures("options_toggle", self.paths.options_toggle_frames)
        self.night_button_assets = self.asset_loader.load_textures("button_night", self.paths.night_buttons)

    def _initialize_ui(self) -> None:
        self.menu_interface = MainMenuInterface(
            width=self.manager.game.width,
            height=self.manager.game.height,
            bg_asset=self.asset_loader.get("menu_background"),
            continue_bg_asset=self.asset_loader.get("continue_background"),
            button_intro_asset=self.asset_loader.get("button_intro"),
            night_button_assets=self.night_button_assets,
            options_toggle_frames=self.option_toggle_assets,
            initial_volume=self.manager.game.audio.master_volume,
        )

    def _load_audio(self) -> None:
        audio = self.manager.game.audio
        audio.load_music(self.paths.menu_music)
        audio.load_sfx("click", self.paths.menu_click_sfx)
        for i, open_sfx_path in enumerate(self.paths.options_open_sfx):
            audio.load_sfx(f"options_open_{i}", open_sfx_path)
            
        self.options_open_sfx_count = len(self.paths.options_open_sfx)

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

        if self.menu_interface:
            self.menu_interface.update(dt)
            
        self.menu_intro_elapsed += dt
        
        music_start_early_seconds = 0.5
        music_start_time = max(0.0, self.fade_in_seconds - music_start_early_seconds)
        
        if self.menu_intro_elapsed >= music_start_time and not self.music_started:
            self.manager.game.audio.play_music()
            self.music_started = True

    def render(self) -> None:
        if not self.menu_interface:
            return
            
        self.menu_interface.render(self.renderer)
        
        # Fade in overlay
        fade_t = min(1.0, self.menu_intro_elapsed / max(0.001, self.fade_in_seconds))
        fade_alpha = int((1.0 - fade_t) * 255)
        if fade_alpha > 0:
            sdl2.SDL_SetRenderDrawBlendMode(self.renderer, sdl2.SDL_BLENDMODE_BLEND)
            sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, fade_alpha)
            rect = sdl2.SDL_Rect(0, 0, self.manager.game.width, self.manager.game.height)
            sdl2.SDL_RenderFillRect(self.renderer, rect)
            
        # Fade out to black on quit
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