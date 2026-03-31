from __future__ import annotations

import ctypes
from pathlib import Path
import random

import sdl2
import sdl2.sdlttf as sdlttf

from src.interfaces.common.assets.asset_loader import TextureAsset
from src.interfaces.common.base_interface import BaseInterface
from src.interfaces.common.text_renderer import render_text
from src.interfaces.main_menu.screens.custom_night import CustomNightAssets, CustomNightMenu
from src.interfaces.main_menu.screens.extras_menu import ExtrasMenu
from src.interfaces.main_menu.screens.jumpscares_menu import JumpscaresMenu
from src.interfaces.main_menu.screens.night_selection import NightSelectionMenu
from src.interfaces.main_menu.screens.options import MainMenuOptionsMenu
from src.interfaces.main_menu.ui.effects import FlickerEffect, ParallaxEffect, ease_out_cubic
from src.interfaces.main_menu.ui.layout import build_main_button_layout, get_scaled_font_size


class MainMenuInterface(BaseInterface):
    def __init__(
        self,
        renderer: int,
        width: int,
        height: int,
        bg_asset: TextureAsset,
        continue_bg_asset: TextureAsset,
        button_intro_asset: TextureAsset,
        night_button_assets: list[TextureAsset],
        options_slider_asset: TextureAsset,
        custom_night_assets: list[list[TextureAsset]],
        custom_night_video: Path,
        extras_video: Path,
        extras_ricky_frames: list[TextureAsset],
        extras_jolly_frames: list[TextureAsset],
        extras_carry_frames: list[TextureAsset],
        extras_sally_frames: list[TextureAsset],
        extras_layla_frames: list[TextureAsset],
        jumpscare_videos: list[Path],
        initial_volume: float = 0.7,
        initial_fullscreen: bool = False,
    ) -> None:
        self.renderer = renderer
        self.width = width
        self.height = height
        self.bg_asset = bg_asset
        self.continue_bg_asset = continue_bg_asset
        self.button_intro_asset = button_intro_asset
        self.night_button_assets = night_button_assets
        self._options_slider_asset = options_slider_asset

        self.startup_fade_seconds = 2.0
        self.startup_zoom_seconds = 2.0
        self.overscan_scale = 1.15
        self._rng = random.Random()

        self._flicker = FlickerEffect(self._rng)
        self._parallax = ParallaxEffect(strength=0.22, smooth_speed=4.0)

        self._elapsed = 0.0
        self._mode = "main"

        self._transition_state: str | None = None
        self._transition_elapsed = 0.0
        self._transition_duration = 1.2
        self._transition_zoom = 0.08
        self._transition_hide_buttons_t = 0.86
        self._custom_night_exiting = False
        self._extras_exiting = False
        self._jumpscares_exiting = False

        # New game transition settings
        self._new_game_transition_duration = 2.5
        self._new_game_zoom_start = 0.0
        self._new_game_zoom_duration = 2.5
        self._new_game_buttons_fade_at = 0.0
        self._new_game_fade_to_black_at = 0.0

        self._main_buttons_visibility = 0.0
        self._main_buttons_fade_seconds = 0.2
        self._main_buttons_offset = int(self.height * 0.02)
        self._main_buttons_draw_offset = 0
        self._main_buttons_intro_done = False

        self._main_buttons = [
            ("new_game", "New Game"),
            ("continue", "Continue"),
            ("options", "Options"),
            ("extras", "Extras"),
            ("custom_night", "Custom night"),
        ]
        self._button_color = sdl2.SDL_Color(0, 0, 0, 255)
        self._button_hover_color = sdl2.SDL_Color(255, 255, 255, 255)
        self._slider_track_color = sdl2.SDL_Color(0, 0, 0, 255)
        self._slider_fill_color = sdl2.SDL_Color(0, 0, 0, 255)
        self._slider_knob_color = sdl2.SDL_Color(140, 126, 106, 255)

        self._menu_font = self._open_menu_font(self._get_scaled_font_size())
        self._back_font = self._open_menu_font(self._get_scaled_back_font_size())
        self._custom_night_back_font = self._open_menu_font(self._get_scaled_custom_night_back_font_size())

        self._main_button_layout: list[tuple[str, bytes, int, int, int, int]] = []
        self._last_text_anchor_dx = 0
        self._last_text_anchor_dy = 0

        self._options_menu = MainMenuOptionsMenu(
            width=self.width,
            height=self.height,
            menu_font=self._menu_font,
            back_font=self._back_font,
            button_color=self._button_color,
            button_hover_color=self._button_hover_color,
            slider_track_color=self._slider_track_color,
            slider_fill_color=self._slider_fill_color,
            slider_knob_color=self._slider_knob_color,
            slider_knob_asset=self._options_slider_asset,
            initial_volume=initial_volume,
            initial_fullscreen=initial_fullscreen,
        )

        self._night_selection_menu = NightSelectionMenu(
            width=self.width,
            height=self.height,
            button_intro_asset=self.button_intro_asset,
            night_button_assets=self.night_button_assets,
        )
        self._night_selection_menu.update_fonts(self._back_font)
        self._night_selection_menu.update_colors(self._button_color, self._button_hover_color)

        if len(custom_night_assets) < 5:
            raise ValueError("Custom night assets must include 5 texture sets in order.")
        custom_assets = CustomNightAssets(
            carry=custom_night_assets[0],
            jolly=custom_night_assets[1],
            layla=custom_night_assets[2],
            ricky=custom_night_assets[3],
            sally=custom_night_assets[4],
        )
        self._custom_night_menu = CustomNightMenu(
            renderer=self.renderer,
            width=self.width,
            height=self.height,
            video_path=custom_night_video,
            assets=custom_assets,
            back_font=self._custom_night_back_font,
        )
        self._extras_menu = ExtrasMenu(
            renderer=self.renderer,
            width=self.width,
            height=self.height,
            video_path=extras_video,
            ricky_frames=extras_ricky_frames,
            jolly_frames=extras_jolly_frames,
            carry_frames=extras_carry_frames,
            sally_frames=extras_sally_frames,
            layla_frames=extras_layla_frames,
        )
        self._jumpscares_menu = JumpscaresMenu(
            renderer=self.renderer,
            width=self.width,
            height=self.height,
            video_paths=list(jumpscare_videos),
            back_font=self._back_font,
        )
        self._rebuild_layouts()

    def _get_scaled_font_size(self) -> int:
        return get_scaled_font_size(self.height, base_size=30, min_size=12)

    def _get_scaled_back_font_size(self) -> int:
        return get_scaled_font_size(self.height, base_size=22, min_size=9)

    def _get_scaled_custom_night_back_font_size(self) -> int:
        return get_scaled_font_size(self.height, base_size=26, min_size=10)

    def _open_menu_font(self, font_size: int) -> int:
        font_path = Path("assets/Fonts/Broadway Regular.ttf")
        if not font_path.exists():
            raise RuntimeError(f"Menu font not found: {font_path}")

        font = sdlttf.TTF_OpenFont(str(font_path).encode("utf-8"), font_size)
        if not font:
            raise RuntimeError("Failed to load Broadway Regular font.")

        return font

    def set_view_size(self, width: int, height: int) -> None:
        self.width = max(1, width)
        self.height = max(1, height)
        self._main_buttons_offset = int(self.height * 0.02)

        if self._menu_font:
            sdlttf.TTF_CloseFont(self._menu_font)
        if hasattr(self, "_back_font") and self._back_font:
            sdlttf.TTF_CloseFont(self._back_font)
        if hasattr(self, "_custom_night_back_font") and self._custom_night_back_font:
            sdlttf.TTF_CloseFont(self._custom_night_back_font)

        self._menu_font = self._open_menu_font(self._get_scaled_font_size())
        self._back_font = self._open_menu_font(self._get_scaled_back_font_size())
        self._custom_night_back_font = self._open_menu_font(self._get_scaled_custom_night_back_font_size())

        self._rebuild_layouts()
        self._options_menu.update_fonts(self._menu_font, self._back_font)
        self._options_menu.set_view_size(self.width, self.height)
        self._night_selection_menu.set_view_size(self.width, self.height)
        self._night_selection_menu.update_fonts(self._back_font)
        self._custom_night_menu.update_font(self._custom_night_back_font)
        self._custom_night_menu.set_view_size(self.width, self.height)
        self._extras_menu.set_view_size(self.width, self.height)
        self._jumpscares_menu.update_font(self._back_font)
        self._jumpscares_menu.set_view_size(self.width, self.height)

    def _rebuild_layouts(self) -> None:
        self._main_button_layout = build_main_button_layout(
            width=self.width,
            height=self.height,
            menu_font=self._menu_font,
            buttons=self._main_buttons,
        )

    def _start_custom_night_transition(self) -> None:
        if self._transition_state or self._mode != "main":
            return
        self._transition_state = "to_custom_night"
        self._transition_elapsed = 0.0

    def _start_extras_transition(self) -> None:
        if self._transition_state or self._mode != "main":
            return
        self._transition_state = "to_extras"
        self._transition_elapsed = 0.0

    def start_new_game_transition(self) -> None:
        """Start the new game transition with slow zoom and fade."""
        if self._transition_state or self._mode != "main":
            return
        self._transition_state = "to_new_game"
        self._transition_elapsed = 0.0

    def is_new_game_transition_complete(self) -> bool:
        """Check if the new game transition has finished."""
        return self._transition_state == "to_new_game" and self._transition_elapsed >= self._new_game_transition_duration

    def _should_show_main_buttons(self) -> bool:
        zoom_t = min(self._elapsed / max(0.001, self.startup_zoom_seconds), 1.0)
        return zoom_t >= 1.0

    def _update_main_button_visibility(self, dt: float) -> None:
        if self._transition_state in ("to_custom_night", "to_extras", "to_new_game"):
            target = 0.0
        elif not self._main_buttons_intro_done:
            if self._mode != "main":
                target = 0.0
            else:
                target = 1.0 if self._should_show_main_buttons() else 0.0
        else:
            if self._mode == "main":
                self._main_buttons_visibility = 1.0
                self._main_buttons_draw_offset = 0
            return

        step = dt / max(0.001, self._main_buttons_fade_seconds)
        if target > self._main_buttons_visibility:
            self._main_buttons_visibility = min(1.0, self._main_buttons_visibility + step)
        else:
            self._main_buttons_visibility = max(0.0, self._main_buttons_visibility - step)

        eased = ease_out_cubic(self._main_buttons_visibility)
        self._main_buttons_draw_offset = int((1.0 - eased) * self._main_buttons_offset)

        if (
            not self._main_buttons_intro_done
            and self._mode == "main"
            and target >= 1.0
            and self._main_buttons_visibility >= 1.0
        ):
            self._main_buttons_intro_done = True

    def update(self, dt: float) -> None:
        self._elapsed += dt
        self._flicker.update(dt)
        self._parallax.update(dt, self.width, self.height)

        if self._transition_state in (
            "to_new_game",
            "to_custom_night",
            "to_extras",
            "from_extras",
            "from_custom_night",
            "to_jumpscares",
            "from_jumpscares",
        ):
            self._transition_elapsed += dt
            duration = self._new_game_transition_duration if self._transition_state == "to_new_game" else self._transition_duration
            if self._transition_elapsed >= duration:
                self._transition_elapsed = duration
                if self._transition_state == "to_custom_night":
                    self._transition_state = None
                    self._mode = "custom_night"
                    self._custom_night_exiting = False
                    self._custom_night_menu.reset_fade()
                elif self._transition_state == "to_extras":
                    self._transition_state = None
                    self._mode = "extras"
                    self._extras_exiting = False
                    self._extras_menu.reset_fade()
                elif self._transition_state == "to_jumpscares":
                    self._transition_state = None
                    self._mode = "jumpscares"
                    self._jumpscares_exiting = False
                    self._jumpscares_menu.reset_fade()
                    self._jumpscares_menu.reset_video()
                elif self._transition_state == "to_new_game":
                    # Keep this state so MenuScene can detect completion and transition scenes.
                    pass
                else:
                    self._transition_state = None

        if self._mode == "custom_night":
            self._custom_night_menu.update(dt)
            if self._custom_night_exiting and self._custom_night_menu.exit_fade_complete():
                self._custom_night_exiting = False
                self._mode = "main"
                self._transition_state = "from_custom_night"
                self._transition_elapsed = 0.0
                self._main_buttons_visibility = 1.0
                self._main_buttons_draw_offset = 0
                self._main_buttons_intro_done = True
        elif self._mode == "extras":
            self._extras_menu.update(dt)
            if self._extras_exiting and self._extras_menu.exit_fade_complete():
                self._extras_exiting = False
                self._mode = "main"
                self._transition_state = "from_extras"
                self._transition_elapsed = 0.0
                self._main_buttons_visibility = 1.0
                self._main_buttons_draw_offset = 0
                self._main_buttons_intro_done = True
        elif self._mode == "jumpscares":
            self._jumpscares_menu.update(dt)
            if self._jumpscares_exiting and self._jumpscares_menu.exit_fade_complete():
                self._jumpscares_exiting = False
                self._mode = "extras"
                self._transition_state = "from_jumpscares"
                self._transition_elapsed = 0.0
                self._main_buttons_visibility = 1.0
                self._main_buttons_draw_offset = 0
                self._main_buttons_intro_done = True
                # Reset extras menu fade and ensure Characters button is selected
                self._extras_menu.reset_fade()
        elif self._mode == "options":
            self._options_menu.update(dt)

        self._update_main_button_visibility(dt)

    def _point_in_rect(self, x: int, y: int, rect: sdl2.SDL_Rect) -> bool:
        return x >= rect.x and x < (rect.x + rect.w) and y >= rect.y and y < (rect.y + rect.h)

    def get_volume(self) -> float:
        return self._options_menu.get_volume()

    def get_mode(self) -> str:
        return self._mode

    def is_custom_night_exiting(self) -> bool:
        return self._custom_night_exiting

    def is_transitioning_to_custom_night(self) -> bool:
        return self._transition_state == "to_custom_night"

    def is_extras_exiting(self) -> bool:
        return self._extras_exiting

    def is_transitioning_to_extras(self) -> bool:
        return self._transition_state == "to_extras"

    def is_transitioning_to_jumpscares(self) -> bool:
        return self._transition_state == "to_jumpscares"

    def is_extras_fade_in_complete(self) -> bool:
        return self._mode == "extras" and self._extras_menu.fade_in_complete()

    def is_jumpscares_fade_in_complete(self) -> bool:
        return self._mode == "jumpscares" and self._jumpscares_menu.fade_in_complete()

    def handle_mouse_down(self, x: int, y: int) -> dict[str, object] | None:
        if self._transition_state:
            return None

        if self._mode == "custom_night":
            if self._custom_night_exiting:
                return None
            action = self._custom_night_menu.handle_mouse_down(x, y)
            if action and action.get("type") == "back_to_main":
                self._custom_night_menu.start_exit_fade()
                self._custom_night_exiting = True
                return {"type": "custom_night_back"}
            return action

        if self._mode == "extras":
            if self._extras_exiting:
                return None
            action = self._extras_menu.handle_mouse_down(x, y)
            if action and action.get("type") == "back_to_main":
                self._extras_menu.start_exit_fade()
                self._extras_exiting = True
                return {"type": "extras_back"}
            if action and action.get("type") == "extras_select" and action.get("button") == "jumpscares":
                self._transition_state = "to_jumpscares"
                self._transition_elapsed = 0.0
                return {"type": "open_jumpscares"}
            return action

        if self._mode == "jumpscares":
            if self._jumpscares_exiting:
                return None
            action = self._jumpscares_menu.handle_mouse_down(x, y)
            if action and action.get("type") == "back_to_extras":
                self._jumpscares_menu.start_exit_fade()
                self._jumpscares_exiting = True
                return {"type": "jumpscares_back"}
            return action

        if self._mode == "main":
            if self._main_buttons_visibility <= 0.0:
                return None
            for button_id, _label_bytes, base_x, base_y, text_w, text_h in self._main_button_layout:
                rect = sdl2.SDL_Rect(
                    base_x + self._last_text_anchor_dx,
                    base_y + self._last_text_anchor_dy + self._main_buttons_draw_offset,
                    text_w,
                    text_h,
                )
                if not self._point_in_rect(x, y, rect):
                    continue
                if button_id == "options":
                    self._mode = "options"
                    return {"type": "open_options"}
                elif button_id == "new_game":
                    self.start_new_game_transition()
                    return {"type": "start_new_game"}
                elif button_id == "continue":
                    self._mode = "night_selection"
                    self._night_selection_menu.active = True
                    return {"type": "open_continue"}
                elif button_id == "extras":
                    self._start_extras_transition()
                    return {"type": "open_extras"}
                elif button_id == "custom_night":
                    self._start_custom_night_transition()
                    return {"type": "open_custom_night"}
                return {"type": "main_button", "button": button_id}
            return None

        if self._mode == "night_selection":
            action = self._night_selection_menu.handle_mouse_down(
                x=x,
                y=y,
                anchor_dx=self._last_text_anchor_dx,
                anchor_dy=self._last_text_anchor_dy,
            )
            if action and action.get("type") == "back_to_main":
                self._mode = "main"
                return {"type": "back_to_main"}
            return action

        action = self._options_menu.handle_mouse_down(
            x=x,
            y=y,
            anchor_dx=self._last_text_anchor_dx,
            anchor_dy=self._last_text_anchor_dy,
        )
        if action and action.get("type") == "back_to_main":
            self._mode = "main"
            return {"type": "back_to_main"}
        return action

    def handle_mouse_motion(self, x: int, _y: int) -> dict[str, object] | None:
        if self._mode != "options":
            return None
        return self._options_menu.handle_mouse_motion(
            x=x,
            anchor_dx=self._last_text_anchor_dx,
            anchor_dy=self._last_text_anchor_dy,
        )

    def handle_mouse_up(self, _x: int, _y: int) -> None:
        if self._mode == "options":
            self._options_menu.handle_mouse_up()

    def is_point_over_any_button(self, x: int, y: int) -> bool:
        if self._transition_state:
            return False

        if self._mode == "custom_night":
            if self._custom_night_exiting:
                return False
            return self._custom_night_menu.is_point_over_back(x, y)

        if self._mode == "extras":
            if self._extras_exiting:
                return False
            return self._extras_menu.is_point_over_any_button(x, y)

        if self._mode == "jumpscares":
            if self._jumpscares_exiting:
                return False
            return self._jumpscares_menu.is_point_over_any_button(x, y)

        if self._mode == "main":
            if self._main_buttons_visibility <= 0.0:
                return False
            for _button_id, _label_bytes, base_x, base_y, text_w, text_h in self._main_button_layout:
                left = base_x + self._last_text_anchor_dx
                top = base_y + self._last_text_anchor_dy + self._main_buttons_draw_offset
                if x >= left and x < (left + text_w) and y >= top and y < (top + text_h):
                    return True
            return False

        if self._mode == "night_selection":
            return False

        return self._options_menu.is_point_over_any_button(
            x=x,
            y=y,
            anchor_dx=self._last_text_anchor_dx,
            anchor_dy=self._last_text_anchor_dy,
        )

    def _render_main_buttons(self, renderer: int, anchor_dx: int, anchor_dy: int) -> None:
        visibility = self._main_buttons_visibility
        if visibility <= 0.0:
            return

        eased = ease_out_cubic(visibility)
        alpha = int(255 * eased)
        offset_y = self._main_buttons_draw_offset

        mouse_x = ctypes.c_int(0)
        mouse_y = ctypes.c_int(0)
        sdl2.SDL_GetMouseState(ctypes.byref(mouse_x), ctypes.byref(mouse_y))

        for _button_id, label_bytes, base_x, base_y, text_w, text_h in self._main_button_layout:
            dst = sdl2.SDL_Rect(base_x + anchor_dx, base_y + anchor_dy + offset_y, text_w, text_h)
            is_hovered = self._point_in_rect(mouse_x.value, mouse_y.value, dst)

            if is_hovered and alpha > 0:
                pad = max(4, int(self.height * 0.006))
                bg_rect = sdl2.SDL_Rect(
                    dst.x - pad,
                    dst.y - pad,
                    dst.w + (pad * 2),
                    dst.h + (pad * 2),
                )
                sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
                sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, alpha)
                sdl2.SDL_RenderFillRect(renderer, bg_rect)

            base_color = self._button_hover_color if is_hovered else self._button_color
            render_color = sdl2.SDL_Color(base_color.r, base_color.g, base_color.b, alpha)
            render_text(renderer, self._menu_font, label_bytes, render_color, dst.x, dst.y)

    def _render_options_menu(self, renderer: int, anchor_dx: int, anchor_dy: int) -> None:
        self._options_menu.render(
            renderer=renderer,
            anchor_dx=anchor_dx,
            anchor_dy=anchor_dy,
            render_text=render_text,
        )

    def _render_flicker_overlay(self, renderer: int) -> None:
        if self._flicker.alpha <= 0:
            return

        sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, self._flicker.alpha)
        rect = sdl2.SDL_Rect(0, 0, self.width, self.height)
        sdl2.SDL_RenderFillRect(renderer, rect)

    def _render_startup_fade(self, renderer: int) -> None:
        fade_t = min(self._elapsed / self.startup_fade_seconds, 1.0)
        if fade_t >= 1.0:
            return

        alpha = int((1.0 - fade_t) * 255)
        sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, alpha)
        full = sdl2.SDL_Rect(0, 0, self.width, self.height)
        sdl2.SDL_RenderFillRect(renderer, full)

    def _render_transition_fade(self, renderer: int, t: float) -> None:
        if t <= 0:
            return

        alpha = int(max(0.0, min(1.0, t)) * 255)
        sdl2.SDL_SetRenderDrawBlendMode(renderer, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, alpha)
        rect = sdl2.SDL_Rect(0, 0, self.width, self.height)
        sdl2.SDL_RenderFillRect(renderer, rect)

    def render(self, renderer: int) -> None:
        if self._mode == "extras":
            self._extras_menu.render(renderer)
            return
        if self._mode == "jumpscares":
            self._jumpscares_menu.render(renderer)
            return
        if self._mode == "custom_night":
            self._custom_night_menu.render(renderer)
            return

        transition_t = 0.0
        transition_zoom_t = 0.0
        if self._transition_state == "to_new_game":
            new_game_t = min(1.0, self._transition_elapsed / max(0.001, self._new_game_transition_duration))
            zoom_elapsed = max(0.0, self._transition_elapsed - self._new_game_zoom_start)
            transition_zoom_t = min(1.0, zoom_elapsed / max(0.001, self._new_game_zoom_duration))
            fade_start_t = max(0.0, min(1.0, self._new_game_fade_to_black_at))
            if new_game_t >= fade_start_t:
                transition_t = (new_game_t - fade_start_t) / max(0.001, 1.0 - fade_start_t)
        elif self._transition_state in ("to_custom_night", "to_extras"):
            transition_t = min(1.0, self._transition_elapsed / self._transition_duration)
            transition_zoom_t = transition_t
        elif self._transition_state == "from_custom_night":
            transition_t = 1.0 - min(1.0, self._transition_elapsed / self._transition_duration)
            transition_zoom_t = 0.0
        elif self._transition_state == "from_extras":
            transition_t = 1.0 - min(1.0, self._transition_elapsed / self._transition_duration)
        elif self._transition_state == "from_jumpscares":
            transition_t = 1.0 - min(1.0, self._transition_elapsed / self._transition_duration)

        fit_scale = max(self.width / self.bg_asset.width, self.height / self.bg_asset.height)
        zoom_t = min(self._elapsed / self.startup_zoom_seconds, 1.0)
        eased_zoom = ease_out_cubic(zoom_t)
        zoom_multiplier = 1.08 - (0.08 * eased_zoom)
        if self._transition_state == "to_new_game":
            zoom_multiplier *= 1.0 + (0.18 * transition_zoom_t)
        else:
            zoom_multiplier *= 1.0 + (self._transition_zoom * transition_zoom_t)

        render_scale = fit_scale * self.overscan_scale * zoom_multiplier
        draw_w = int(self.bg_asset.width * render_scale)
        draw_h = int(self.bg_asset.height * render_scale)

        max_x = max(0.0, (draw_w - self.width) / 2.0)
        max_y = max(0.0, (draw_h - self.height) / 2.0)

        parallax_x, parallax_y = self._parallax.offset(max_x, max_y)

        base_dest_x = int((self.width - draw_w) / 2)
        base_dest_y = int((self.height - draw_h) / 2)
        dest_x = int(base_dest_x + parallax_x)
        dest_y = int(base_dest_y + parallax_y)

        sdl2.SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255)
        sdl2.SDL_RenderClear(renderer)

        dst = sdl2.SDL_Rect(dest_x, dest_y, draw_w, draw_h)

        current_bg = self.continue_bg_asset if self._mode == "night_selection" else self.bg_asset
        sdl2.SDL_RenderCopy(renderer, current_bg.texture, None, dst)

        text_anchor_dx = dest_x - base_dest_x
        text_anchor_dy = dest_y - base_dest_y
        self._last_text_anchor_dx = text_anchor_dx
        self._last_text_anchor_dy = text_anchor_dy

        if self._mode == "main":
            if self._main_buttons_visibility > 0.0:
                self._render_main_buttons(renderer, text_anchor_dx, text_anchor_dy)
        elif self._mode == "night_selection":
            self._night_selection_menu.render(renderer, text_anchor_dx, text_anchor_dy)
        else:
            self._render_options_menu(renderer, text_anchor_dx, text_anchor_dy)

        self._render_flicker_overlay(renderer)
        self._render_startup_fade(renderer)
        self._render_transition_fade(renderer, transition_t)

    def shutdown(self) -> None:
        if self._menu_font:
            sdlttf.TTF_CloseFont(self._menu_font)
            self._menu_font = None
        if hasattr(self, "_back_font") and self._back_font:
            sdlttf.TTF_CloseFont(self._back_font)
            self._back_font = None
        if hasattr(self, "_custom_night_back_font") and self._custom_night_back_font:
            sdlttf.TTF_CloseFont(self._custom_night_back_font)
            self._custom_night_back_font = None
        self._custom_night_menu.shutdown()
        self._extras_menu.shutdown()
        self._jumpscares_menu.shutdown()
