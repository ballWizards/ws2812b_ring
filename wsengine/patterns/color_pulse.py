"""Monochrome pulsing pattern using a single color.

Fades a single color in and out for a soft breathing effect.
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
    return (c >> 16) & 0xFF, (c >> 8) & 0xFF, c & 0xFF


class ColorPulse(DefaultPattern):
    """A gentle breathing animation with one color."""

    number_of_colors = 1

    def __init__(self, *, led_count: int, speed: float = 0.05) -> None:
        """Create the color pulse pattern.

        Args:
            led_count: Number of LEDs.
            speed: Step per frame (0–1); higher is faster.
        """
        super().__init__(led_count=led_count)
        self._t = 0.0
        self._dt = max(0.001, float(speed))
        self._direction = 1.0

    def is_cyclical(self) -> bool:
        return True

    def get_next_array(self) -> List[int]:
        """Generate the next breathing frame."""
        (c0,) = self._colors
        r0, g0, b0 = _unpack(c0)

        # Compute brightness factor using a triangle wave between 0.2 and 1.0
        factor = 0.2 + 0.8 * self._t
        r = int(r0 * factor)
        g = int(g0 * factor)
        b = int(b0 * factor)
        frame = [Color(r, g, b) for _ in range(self.led_count)]

        # Advance triangle phase
        self._t += self._dt * self._direction
        if self._t >= 1.0:
            self._t = 1.0
            self._direction = -1.0
        elif self._t <= 0.0:
            self._t = 0.0
            self._direction = 1.0
        return frame