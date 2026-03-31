from __future__ import annotations

from pathlib import Path

import sdl2

from src.interfaces.common.assets.asset_loader import AssetLoader, TextureAsset
from src.interfaces.common.base_interface import BaseInterface


class LoadingScreenInterface(BaseInterface):
    """Loading screen that shows morn.png with a filling button, then fades to dark.png."""

    def __init__(
        self,
        renderer: int,
        width: int,
        height: int,
        loader: AssetLoader,
        morn_path: Path,
        dark_path: Path,
        button_path: Path,
    ) -> None:
        self.renderer = renderer
        self.width = width
        self.height = height
        self.loader = loader

        # Load assets
        self._morn_asset: TextureAsset | None = None
        self._dark_asset: TextureAsset | None = None
        self._button_asset: TextureAsset | None = None
        self._assets_loaded = False

        self._morn_path = morn_path
        self._dark_path = dark_path
        self._button_path = button_path

        # Loading progress (0.0 to 1.0)
        self._progress = 0.0
        self._target_progress = 0.0

        # Phase tracking
        self._phase = "loading"  # "loading", "fade_to_dark", "complete"
        self._fade_elapsed = 0.0
        self._fade_duration = 1.5  # seconds for morn→dark fade

        # Button fill animation
        self._fill_duration = 0.3  # seconds to smooth fill updates
        self._button_base_alpha = 255

    def load_assets(self) -> None:
        """Load the loading screen assets."""
        if self._assets_loaded:
            return
        self._morn_asset = self.loader.load_texture("loading_morn", self._morn_path)
        self._dark_asset = self.loader.load_texture("loading_dark", self._dark_path)
        self._button_asset = self.loader.load_texture("loading_button_night1", self._button_path)
        # Keep the loading fill visually stable while clipping during reveal.
        sdl2.SDL_SetTextureScaleMode(self._button_asset.texture, sdl2.SDL_ScaleModeNearest)
        self._assets_loaded = True

    def set_progress(self, progress: float) -> None:
        """Set the loading progress (0.0 to 1.0)."""
        self._target_progress = max(0.0, min(1.0, progress))

    def start_fade_to_dark(self) -> None:
        """Begin the morn→dark transition."""
        self._phase = "fade_to_dark"
        self._fade_elapsed = 0.0

    def is_fade_complete(self) -> bool:
        """Check if the fade to dark has finished."""
        return self._phase == "complete"

    def update(self, dt: float) -> None:
        """Update animations and transitions."""
        # Smooth progress updates
        if self._progress < self._target_progress:
            step = dt / max(0.001, self._fill_duration)
            self._progress = min(self._target_progress, self._progress + step)

        # Handle fade transition
        if self._phase == "fade_to_dark":
            self._fade_elapsed += dt
            if self._fade_elapsed >= self._fade_duration:
                self._fade_elapsed = self._fade_duration
                self._phase = "complete"

    def render(self, renderer: int | None = None) -> None:
        """Render the loading screen."""
        if not self._assets_loaded:
            return

        renderer = renderer or self.renderer

        # Calculate background dimensions (cover screen)
        if self._morn_asset:
            bg_w, bg_h = self._morn_asset.width, self._morn_asset.height
            scale = max(self.width / bg_w, self.height / bg_h)
            draw_w = int(bg_w * scale)
            draw_h = int(bg_h * scale)
            draw_x = (self.width - draw_w) // 2
            draw_y = (self.height - draw_h) // 2

            # Render morn background
            dst = sdl2.SDL_Rect(draw_x, draw_y, draw_w, draw_h)
            sdl2.SDL_RenderCopy(renderer, self._morn_asset.texture, None, dst)

            # Render dark overlay with fade
            if self._phase in ("fade_to_dark", "complete") and self._dark_asset:
                fade_t = min(1.0, self._fade_elapsed / max(0.001, self._fade_duration))
                # Ease out for smooth fade
                eased = 1.0 - ((1.0 - fade_t) ** 3)
                alpha = int(eased * 255)
                
                # Render dark image with alpha blending
                sdl2.SDL_SetTextureBlendMode(self._dark_asset.texture, sdl2.SDL_BLENDMODE_BLEND)
                sdl2.SDL_SetTextureAlphaMod(self._dark_asset.texture, alpha)
                sdl2.SDL_RenderCopy(renderer, self._dark_asset.texture, None, dst)
                sdl2.SDL_SetTextureAlphaMod(self._dark_asset.texture, 255)

        # Render button with fill effect in bottom-right corner
        button_alpha = self._button_base_alpha
        if self._phase in ("fade_to_dark", "complete"):
            fade_t = min(1.0, self._fade_elapsed / max(0.001, self._fade_duration))
            eased = 1.0 - ((1.0 - fade_t) ** 3)
            button_alpha = int(self._button_base_alpha * (1.0 - eased))

        if self._button_asset:
            self._render_fill_button(renderer, button_alpha)

    def _render_fill_button(self, renderer: int, button_alpha: int) -> None:
        """Render the night button with alpha-only fill reveal."""
        if button_alpha <= 0:
            return

        btn_w, btn_h = self._button_asset.width, self._button_asset.height
        
        # Scale button to fit nicely in corner (about 15% of screen height)
        scale = (self.height * 0.15) / btn_h
        scaled_w = int(btn_w * scale)
        scaled_h = int(btn_h * scale)
        
        # Position in bottom-right with padding
        padding = int(self.width * 0.03)
        dst_x = self.width - scaled_w - padding
        dst_y = self.height - scaled_h - padding

        # Render base button (dimmed)
        dst = sdl2.SDL_Rect(dst_x, dst_y, scaled_w, scaled_h)
        sdl2.SDL_SetTextureBlendMode(self._button_asset.texture, sdl2.SDL_BLENDMODE_BLEND)
        base_alpha = int(button_alpha * 0.35)
        sdl2.SDL_SetTextureAlphaMod(self._button_asset.texture, max(0, min(255, base_alpha)))
        sdl2.SDL_RenderCopy(renderer, self._button_asset.texture, None, dst)

        # Render completed portion at full alpha using destination clip rect.
        # This keeps source/destination mapping stable (no per-frame source rect changes),
        # preserving PNG transparency and preventing shimmer/jitter while filling.
        progress = max(0.0, min(1.0, self._progress))
        reveal_h = int(round(scaled_h * progress))
        if reveal_h > 0:
            clip_rect = sdl2.SDL_Rect(dst_x, dst_y + (scaled_h - reveal_h), scaled_w, reveal_h)
            sdl2.SDL_RenderSetClipRect(renderer, clip_rect)
            sdl2.SDL_SetTextureAlphaMod(self._button_asset.texture, max(0, min(255, button_alpha)))
            sdl2.SDL_RenderCopy(renderer, self._button_asset.texture, None, dst)
            sdl2.SDL_RenderSetClipRect(renderer, None)

        sdl2.SDL_SetTextureAlphaMod(self._button_asset.texture, 255)

    def shutdown(self) -> None:
        """Clean up resources."""
        # Assets are managed by AssetLoader, no explicit cleanup needed
        pass