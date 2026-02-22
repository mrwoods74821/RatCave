from __future__ import annotations


class BaseInterface:
    """Base lifecycle interface for UI components."""

    def set_view_size(self, width: int, height: int) -> None:
        """Update viewport dimensions."""
        return None

    def update(self, dt: float) -> None:
        """Advance interface state."""
        return None

    def render(self, renderer: int, *args, **kwargs) -> None:
        """Draw interface content."""
        return None

    def shutdown(self) -> None:
        """Release interface resources."""
        return None