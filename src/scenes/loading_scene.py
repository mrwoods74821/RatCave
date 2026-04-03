from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import sdl2

from src.interfaces.common.assets.asset_loader import AssetLoader
from src.scenes.base import BaseScene

if TYPE_CHECKING:
    from src.core.scene_manager import SceneManager


class LoadingScene(BaseScene):
    """Scene that handles asset loading with visual feedback."""

    def __init__(
        self,
        manager: SceneManager,
        renderer: int,
        window: int,
        project_root: Path,
    ) -> None:
        super().__init__(manager)
        self.renderer = renderer
        self.window = window
        self.project_root = project_root

        self.asset_loader = AssetLoader(self.renderer)
        self._interface = None

        # Asset paths
        self._morn_path = project_root / "assets" / "Interfaces" / "Loading" / "morn.png"
        self._dark_path = project_root / "assets" / "Interfaces" / "Loading" / "dark.png"
        self._button_path = project_root / "assets" / "Interfaces" / "Menus" / "button_night1.png"
        self._assets_root = project_root / "assets"

        # Loading state
        self._load_steps: list[Path] = []
        self._current_step = 0
        self._loading_complete = False
        self._fade_started = False
        self._ready_for_gameplay = False

        # Fade to black after dark
        self._post_fade_elapsed = 0.0
        self._post_fade_duration = 12.0
        self._entering_sfx_delay = 2.0
        self._entering_sfx_name = "entering_post_load"
        self._entering_sfx_played = False
        self._post_black_started = False
        self._entering_sfx_path = self.project_root / "assets" / "Sounds" / "SFX" / "entering.mp3"

        # Default load list for New Game flow (all files in assets/)
        self._load_steps = self._build_default_load_steps()

    # Only load assets from gameplay-relevant directories.
    _GAMEPLAY_SUBDIRS: list[str] = [
        "Areas",
        "Cameras",
        "Fonts",
        "Interfaces/Inventory",
        "Sounds/SFX",
        "Sounds/Ambience",
    ]

    def _build_default_load_steps(self) -> list[Path]:
        if not self._assets_root.exists():
            return []
        steps: list[Path] = []
        for subdir in self._GAMEPLAY_SUBDIRS:
            target = self._assets_root / subdir
            if not target.is_dir():
                continue
            for p in sorted(target.rglob("*"), key=lambda p: p.as_posix()):
                if p.is_file():
                    steps.append(p)
        return steps

    def set_load_steps(self, steps: list[Path]) -> None:
        """Set the list of assets to load during this scene."""
        if steps:
            self._load_steps = steps

    def _load_asset_file(self, path: Path) -> None:
        image_suffixes = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tga"}
        suffix = path.suffix.lower()
        current_index = self._current_step + 1
        total = max(1, len(self._load_steps))
        rel = path.relative_to(self.project_root).as_posix()

        if suffix in image_suffixes:
            key = f"loading_tex::{rel}"
            self.asset_loader.load_texture(key, path)
            print(f"[loading][texture] {current_index}/{total} {rel}")
            return

        with path.open("rb") as file:
            while file.read(1024 * 1024):
                pass
        print(f"[loading][stream]  {current_index}/{total} {rel}")

    def enter(self) -> None:
        from src.interfaces.loading.loading_screen import LoadingScreenInterface

        self._interface = LoadingScreenInterface(
            renderer=self.renderer,
            width=self.manager.game.width,
            height=self.manager.game.height,
            loader=self.asset_loader,
            morn_path=self._morn_path,
            dark_path=self._dark_path,
            button_path=self._button_path,
        )
        self._interface.load_assets()
        self._current_step = 0
        self._loading_complete = False
        self._fade_started = False
        self._ready_for_gameplay = False
        self._post_fade_elapsed = 0.0
        self._entering_sfx_played = False
        self._post_black_started = False

    def exit(self) -> None:
        if self._interface:
            self._interface.shutdown()
            self._interface = None
        self.asset_loader.destroy_all()

    def handle_event(self, event: sdl2.SDL_Event) -> None:
        # No input handling during loading
        pass

    def update(self, dt: float) -> None:
        if not self._interface:
            return

        # Update interface animations
        self._interface.update(dt)

        if not self._load_steps:
            self._loading_complete = True

        # Progressive asset loading
        if not self._loading_complete and self._current_step < len(self._load_steps):
            path = self._load_steps[self._current_step]
            self._load_asset_file(path)
            self._current_step += 1

            # Update progress
            progress = self._current_step / max(1, len(self._load_steps))
            self._interface.set_progress(progress)

            if self._current_step >= len(self._load_steps):
                self._loading_complete = True

        # Start fade to dark when loading is complete
        if self._loading_complete and not self._fade_started:
            self._interface.set_progress(1.0)
            # Small delay before fade starts
            if self._interface._progress >= 0.99:
                self._fade_started = True
                self._interface.start_fade_to_dark()

        # Post-loading black hold starts immediately when loading is complete.
        if self._loading_complete and not self._post_black_started:
            self._post_black_started = True
            self._post_fade_elapsed = 0.0

        if self._post_black_started:
            self._post_fade_elapsed += dt

            if (not self._entering_sfx_played) and self._post_fade_elapsed >= self._entering_sfx_delay:
                if self._entering_sfx_path.exists():
                    # Prefer SFX channel playback; fallback to music playback for mp3 support edge-cases.
                    if self.manager.game.audio.load_sfx(self._entering_sfx_name, self._entering_sfx_path):
                        self.manager.game.audio.play_sfx(self._entering_sfx_name)
                    elif self.manager.game.audio.load_music(self._entering_sfx_path):
                        self.manager.game.audio.play_music(loops=0)
                self._entering_sfx_played = True

            if self._post_fade_elapsed >= self._post_fade_duration:
                self._ready_for_gameplay = True

    def is_ready_for_gameplay(self) -> bool:
        """Check if loading is complete and ready to transition to gameplay."""
        return self._ready_for_gameplay

    def get_asset_loader(self) -> AssetLoader:
        """Get the asset loader with loaded assets."""
        return self.asset_loader

    def render(self) -> None:
        if not self._interface:
            return

        sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, 255)
        sdl2.SDL_RenderClear(self.renderer)

        self._interface.render(self.renderer)

        # Render post-loading black overlay while hold is active.
        if self._post_black_started:
            sdl2.SDL_SetRenderDrawBlendMode(self.renderer, sdl2.SDL_BLENDMODE_BLEND)
            sdl2.SDL_SetRenderDrawColor(self.renderer, 0, 0, 0, 255)
            rect = sdl2.SDL_Rect(0, 0, self.manager.game.width, self.manager.game.height)
            sdl2.SDL_RenderFillRect(self.renderer, rect)