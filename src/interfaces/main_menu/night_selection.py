from __future__ import annotations

import ctypes
import sdl2
from src.interfaces.common.asset_loader import TextureAsset

class NightSelectionMenu:
    def __init__(
        self,
        width: int,
        height: int,
        button_intro_asset: TextureAsset,
        night_button_assets: list[TextureAsset],
    ) -> None:
        self.width = width
        self.height = height
        self.intro_asset = button_intro_asset
        self.night_button_assets = night_button_assets
        self.active = False
        self.current_page = 0
        
        self._nav_font = 0
        # Darkened colors (from 108 -> 80 and 141 -> 110)
        self._button_color = sdl2.SDL_Color(80, 70, 60, 255)
        self._button_hover_color = sdl2.SDL_Color(110, 100, 85, 255)
        
        self._last_nav_rects: dict[str, sdl2.SDL_Rect] = {}

    def update_fonts(self, nav_font: int) -> None:
        self._nav_font = nav_font

    def update_colors(self, normal: sdl2.SDL_Color, hover: sdl2.SDL_Color) -> None:
        self._button_color = normal
        self._button_hover_color = hover

    def set_view_size(self, width: int, height: int) -> None:
        self.width = width
        self.height = height

    def handle_mouse_down(self, x: int, y: int, anchor_dx: int, anchor_dy: int) -> dict[str, object] | None:
        if not self.active:
            return None
            
        for nav_id, rect in self._last_nav_rects.items():
            if x >= rect.x and x < (rect.x + rect.w) and y >= rect.y and y < (rect.y + rect.h):
                if nav_id == "next":
                    self.current_page = 1
                    return {"type": "nav_click"}
                elif nav_id == "prev":
                    self.current_page = 0
                    return {"type": "nav_click"}
                elif nav_id == "menu_back":
                    self.active = False
                    self.current_page = 0
                    return {"type": "back_to_main"}
        return None

    def _render_nav_text(self, renderer: int, text: str, x: int, y: int, nav_id: str, anchor_dx: int, anchor_dy: int) -> None:
        if not self._nav_font:
            return

        mouse_x = ctypes.c_int(0)
        mouse_y = ctypes.c_int(0)
        sdl2.SDL_GetMouseState(ctypes.byref(mouse_x), ctypes.byref(mouse_y))

        text_bytes = text.encode("utf-8")
        w = ctypes.c_int(0)
        h = ctypes.c_int(0)
        import sdl2.sdlttf as sdlttf
        sdlttf.TTF_SizeUTF8(self._nav_font, text_bytes, ctypes.byref(w), ctypes.byref(h))

        rect = sdl2.SDL_Rect(x + anchor_dx, y + anchor_dy, w.value, h.value)
        self._last_nav_rects[nav_id] = rect

        is_hovered = (mouse_x.value >= rect.x and mouse_x.value < (rect.x + rect.w) and
                      mouse_y.value >= rect.y and mouse_y.value < (rect.y + rect.h))
        color = self._button_hover_color if is_hovered else self._button_color

        surface = sdlttf.TTF_RenderUTF8_Blended(self._nav_font, text_bytes, color)
        if surface:
            texture = sdl2.SDL_CreateTextureFromSurface(renderer, surface)
            if texture:
                sdl2.SDL_RenderCopy(renderer, texture, None, rect)
                sdl2.SDL_DestroyTexture(texture)
            sdl2.SDL_FreeSurface(surface)

    def render(self, renderer: int, anchor_dx: int, anchor_dy: int) -> None:
        if not self.active:
            return

        # Target button height (reduced from 9% to 8% of screen height)
        btn_h = int(self.height * 0.08)
        
        v_spacing = int(self.height * 0.11)
        
        # Calculate total height of a 4-row layout (Page 1 has 4 rows)
        total_h = (4 * btn_h) + (3 * (v_spacing - btn_h))
        start_y = int((self.height - total_h) / 2) - int(self.height * 0.04)
        
        self._last_nav_rects.clear()

        # Options-Menu Back Button Position Logic
        track_w = max(110, int(self.width * 0.16))
        track_x = int((self.width - track_w) / 2) + int(self.width * 0.008)
        row_spacing = int(self.height * 0.085)
        vol_y = int(self.height * 0.5) + row_spacing
        vol_h = int(self.height * 34 / 720.0) # Approximate font height used in options
        track_y = vol_y + vol_h + int(self.height * 0.02)
        track_h = max(6, int(self.height * 0.008))
        
        menu_back_x = track_x - int(self.width * 0.03)
        menu_back_y = track_y + track_h + int(self.height * 0.04)

        if self.current_page == 0:
            # --- PAGE 1: Intro, Night 1, Night 2, Night 3 (Single Column) ---
            # Lowering buttons by 2% (from -3% to -1%)
            page_1_offset = -int(self.height * 0.01)
            
            # 1. Intro Button
            intro_scale = btn_h / self.intro_asset.height
            intro_w = int(self.intro_asset.width * intro_scale)
            intro_dst = sdl2.SDL_Rect(
                int((self.width - intro_w) / 2) + anchor_dx,
                start_y + page_1_offset + anchor_dy,
                intro_w,
                btn_h
            )
            sdl2.SDL_RenderCopy(renderer, self.intro_asset.texture, None, intro_dst)

            # 2. Nights 1, 2, 3
            for i in range(3):
                asset = self.night_button_assets[i]
                scale = btn_h / asset.height
                w = int(asset.width * scale)
                x = int((self.width - w) / 2)
                y = start_y + page_1_offset + ((i + 1) * v_spacing)
                dst = sdl2.SDL_Rect(x + anchor_dx, y + anchor_dy, w, btn_h)
                sdl2.SDL_RenderCopy(renderer, asset.texture, None, dst)

            # Navigation
            nav_x = int(self.width * 0.56)
            nav_y = int(self.height * 0.68)
            self._render_nav_text(renderer, "NEXT", nav_x, nav_y, "next", anchor_dx, anchor_dy)
            
            # Back to Main Menu Button (Matching Options menu exactly)
            self._render_nav_text(renderer, "BACK", menu_back_x, menu_back_y, "menu_back", anchor_dx, anchor_dy)

        else:
            # --- PAGE 2: Night 4, Night 5, Night 6 (Single Column) ---
            for i in range(3):
                asset = self.night_button_assets[i + 3]
                scale = btn_h / asset.height
                w = int(asset.width * scale)
                x = int((self.width - w) / 2)
                y = start_y + (i * v_spacing)
                dst = sdl2.SDL_Rect(x + anchor_dx, y + anchor_dy, w, btn_h)
                sdl2.SDL_RenderCopy(renderer, asset.texture, None, dst)

            # Navigation
            nav_x = int(self.width * 0.56)
            nav_y = int(self.height * 0.68)
            self._render_nav_text(renderer, "BACK", nav_x, nav_y, "prev", anchor_dx, anchor_dy)
