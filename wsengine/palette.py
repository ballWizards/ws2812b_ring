"""Palette utilities for handling rpi_ws281x colors.

Provides helpers to create palettes from RGB tuples and to access the raw
`rpi_ws281x.Color` integers required by the Renderer.
"""
from __future__ import annotations

from typing import Iterable, List, Tuple

try:
    # Color is an int factory: Color(r, g, b) -> int packed for WS281x
    from rpi_ws281x import Color
except Exception:  # pragma: no cover - allows import on non-Pi dev systems
    def Color(r: int, g: int, b: int) -> int:  # type: ignore
        """Fallback Color factory for non-Pi development.

        Packs RGB into a simple 24-bit integer (not hardware-accurate), so unit
        tests or development machines can still import the module.
        """
        return (int(r) & 0xFF) << 16 | (int(g) & 0xFF) << 8 | (int(b) & 0xFF)


class Palette:
    """A simple color collection wrapper."""

    def __init__(self, colors: Iterable[int]):
        """Create a palette.

        Args:
            colors: Iterable of `rpi_ws281x.Color` values (packed ints).
        """
        self.colors: List[int] = list(colors)

    @staticmethod
    def from_rgb_tuples(rgb_list: Iterable[Tuple[int, int, int]]) -> "Palette":
        """Construct a palette from standard (R, G, B) tuples."""
        return Palette(Color(r, g, b) for (r, g, b) in rgb_list)