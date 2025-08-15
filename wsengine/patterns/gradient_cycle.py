"""Gradient cycle pattern.

Interpolates a smooth gradient around the ring and rotates it over time.
"""
from __future__ import annotations

from typing import List, Tuple

try:
    from rpi_ws281x import Color
except Exception:  # pragma: no cover
    def Color(r: int, g: int, b: int) -> int:  # type: ignore
        return (int(r) & 0xFF) << 16 | (int(g) & 0xFF) << 8 | (int(b) & 0xFF)

from .base import DefaultPattern


def _unpack(c: int) -> Tuple[int, int, int]:
    """Unpack a packed Color into (r, g, b)."""
    return (c >> 16) & 0xFF, (c >> 8) & 0xFF, c & 0xFF


def _lerp(a: int, b: int, t: float) -> int:
    """Linear interpolate between two channel values."""
    return int(a + (b - a) * t)


class GradientCycle(DefaultPattern):
    """A rotating gradient using three anchor colors (RGB by default)."""

    number_of_colors = 3

    def __init__(self, *, led_count: int, step: int = 1) -> None:
        """Create the gradient cycle.

        Args:
            led_count: Number of LEDs.
            step: LEDs to rotate per frame.
        """
        super().__init__(led_count=led_count)
        self._offset = 0
        self._step = max(1, step)

    def is_cyclical(self) -> bool:
        return True

    def get_next_array(self) -> List[int]:
        """Generate the next frame by sampling the rotating gradient."""
        c0, c1, c2 = self._colors
        r0, g0, b0 = _unpack(c0)
        r1, g1, b1 = _unpack(c1)
        r2, g2, b2 = _unpack(c2)

        frame: List[int] = []
        # Three segments around the ring; compute which segment each LED falls into
        for i in range(self.led_count):
            idx = (i + self._offset) % self.led_count
            pos = idx / self.led_count
            if pos < 1/3:
                t = pos * 3.0
                r = _lerp(r0, r1, t)
                g = _lerp(g0, g1, t)
                b = _lerp(b0, b1, t)
            elif pos < 2/3:
                t = (pos - 1/3) * 3.0
                r = _lerp(r1, r2, t)
                g = _lerp(g1, g2, t)
                b = _lerp(b1, b2, t)
            else:
                t = (pos - 2/3) * 3.0
                r = _lerp(r2, r0, t)
                g = _lerp(g2, g0, t)
                b = _lerp(b2, b0, t)
            frame.append(Color(r, g, b))

        self._offset = (self._offset + self._step) % self.led_count
        return frame