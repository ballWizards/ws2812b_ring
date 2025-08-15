"""Base class for animation patterns.

Patterns are responsible for generating the next frame (array of Color ints) for
the LED ring. They do **not** communicate with hardware directly.
"""
from __future__ import annotations

from typing import List, Sequence

try:
    from rpi_ws281x import Color
except Exception:  # pragma: no cover
    def Color(r: int, g: int, b: int) -> int:  # type: ignore
        return (int(r) & 0xFF) << 16 | (int(g) & 0xFF) << 8 | (int(b) & 0xFF)


class DefaultPattern:
    """Abstract base for LED patterns.

    Subclasses must override `get_next_array()` and define `number_of_colors > 0`.
    """

    number_of_colors: int = 1  # must be > 0 in subclasses

    def __init__(self, *, led_count: int) -> None:
        """Create a pattern bound to a specific LED count."""
        self.led_count = led_count
        self._colors: List[int] = [Color(255, 0, 0)]  # default red

    # ---- Capability flags ----
    def is_cyclical(self) -> bool:
        """Return whether this pattern is guaranteed to loop seamlessly."""
        return False

    def allows_mismatched_colors(self) -> bool:
        """Whether this pattern may tolerate color count mismatches."""
        return False

    # ---- Color management ----
    def set_colors(self, colors: Sequence[int]) -> None:
        """Set the palette colors for the pattern.

        Args:
            colors: Sequence of packed Color ints.
        """
        if len(colors) != self.number_of_colors and not self.allows_mismatched_colors():
            self.handle_color_mismatch(expected=self.number_of_colors, provided=len(colors))
            # If handler returns, we may still accept a coerced set; default: truncate/extend
        # Coerce to exactly `number_of_colors` by repeating or truncating
        if len(colors) == 0:
            self._colors = [Color(255, 0, 0)] * self.number_of_colors
        else:
            rep = (self.number_of_colors + len(colors) - 1) // len(colors)
            flat = list(colors) * rep
            self._colors = flat[: self.number_of_colors]

    def handle_color_mismatch(self, *, expected: int, provided: int) -> None:
        """Default mismatch handler: log-friendly exception (can be overridden)."""
        # By default we don't raise; we auto-coerce in set_colors. Override to enforce.
        return None

    # ---- Frame generation ----
    def get_next_array(self) -> List[int]:  # pragma: no cover - abstract behavior
        """Return the next frame as a list of Color ints.

        Default behavior: all red frame. Subclasses **must** override.
        """
        return [self._colors[0] for _ in range(self.led_count)]