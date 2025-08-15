"""Rotating chase pattern for a circular LED ring.

Cycles a small number of bright "chasers" around the ring over a dark background.
"""
from __future__ import annotations

from typing import List

try:
    from rpi_ws281x import Color
except Exception:  # pragma: no cover
    def Color(r: int, g: int, b: int) -> int:  # type: ignore
        return (int(r) & 0xFF) << 16 | (int(g) & 0xFF) << 8 | (int(b) & 0xFF)

from .base import DefaultPattern


class RotatingChase(DefaultPattern):
    """A simple rotating chase with two colors alternating."""

    number_of_colors = 2

    def __init__(self, *, led_count: int, chase_size: int = 5, step: int = 1) -> None:
        """Create the rotating chase.

        Args:
            led_count: Number of LEDs.
            chase_size: Size of the bright segment.
            step: LEDs to advance per frame.
        """
        super().__init__(led_count=led_count)
        self._pos = 0
        self._size = max(1, chase_size)
        self._step = max(1, step)

    def is_cyclical(self) -> bool:  # seamless loop on a ring
        return True

    def get_next_array(self) -> List[int]:
        """Generate the next frame for the chase."""
        c1, c2 = self._colors
        frame = [c2] * self.led_count  # background color
        # Paint a block of c1 wrapping around the ring
        for i in range(self._size):
            idx = (self._pos + i) % self.led_count
            frame[idx] = c1
        # Advance position for next frame
        self._pos = (self._pos + self._step) % self.led_count
        return frame