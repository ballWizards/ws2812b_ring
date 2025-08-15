"""Renderer: the only class that talks to the WS2812B hardware.

It holds a PixelStrip and exposes methods to set brightness and render a full
frame. It also implements a blocking error display (red/amber blink codes).
"""
from __future__ import annotations

import time
from typing import List

from .config import Config
from .brightness import BrightnessController

try:
    from rpi_ws281x import PixelStrip, Color
except Exception:  # pragma: no cover - allow import off hardware
    class PixelStrip:  # type: ignore
        """Fallback stub for development without hardware."""

        def __init__(self, *args, **kwargs):
            self._count = args[0] if args else kwargs.get("num", 1)
            self._brightness = kwargs.get("brightness", 0)

        def begin(self):
            pass

        def numPixels(self):
            return self._count

        def setPixelColor(self, i: int, color: int):
            pass

        def setBrightness(self, b: int):
            self._brightness = b

        def show(self):
            pass

    def Color(r: int, g: int, b: int) -> int:  # type: ignore
        return (r & 0xFF) << 16 | (g & 0xFF) << 8 | (b & 0xFF)


class Renderer:
    """Low-level LED strip controller (no animation logic).

    Responsibilities:
    - Initialize `PixelStrip` using config
    - Apply brightness (hardware or software)
    - Validate and push frames to LEDs
    - Display blocking error blink codes
    """

    def __init__(self, cfg: Config) -> None:
        """Create the renderer and initialize the LED strip.

        Args:
            cfg: Aggregated configuration.
        """
        self.cfg = cfg
        self.led_count = cfg.led.led_count
        self.brightness_mode = cfg.brightness.brightness_mode

        # Initialize hardware strip
        self.strip = PixelStrip(
            self.led_count,
            cfg.led.pin,
            cfg.led.frequency,
            cfg.led.dma_channel,
            cfg.led.inversion,
            cfg.led.brightness,
            cfg.led.channel,
        )
        self.strip.begin()  # Initialize communication with the strip

        # Apply initial brightness via the current controller state
        self.set_brightness(BrightnessController.get_current(), immediate=True)

    def set_brightness(self, level: int, *, immediate: bool = False) -> None:
        """Apply a new brightness value.

        In hardware mode, defers visual effect until next `render_frame()` to
        avoid mid-frame flicker.

        Args:
            level: Brightness 0–255.
            immediate: Ignored in hardware; included for parity with software.
        """
        if self.brightness_mode == "hardware":
            # Hardware brightness is stored inside the strip; next show() applies it
            self.strip.setBrightness(int(level))
        else:
            # In software mode, we simply store the level; scaling happens per-frame
            self._soft_brightness = int(level)

    def _apply_software_brightness(self, color: int, level: int) -> int:
        """Scale a packed Color by a brightness level (0–255).

        Note:
            This is a simplistic linear scaler. If gamma is desired, handle it
            at pattern or controller level.
        """
        # Unpack assuming RGB ordering inside Color() fallback; rpi_ws281x packs GRB
        r = (color >> 16) & 0xFF
        g = (color >> 8) & 0xFF
        b = color & 0xFF
        scale = max(0, min(level, 255)) / 255.0
        r = int(r * scale)
        g = int(g * scale)
        b = int(b * scale)
        return Color(r, g, b)

    def render_frame(self, frame: List[int]) -> None:
        """Render a single frame to the LED strip.

        Args:
            frame: List of packed `Color` ints; length must equal `led_count`.

        Raises:
            ValueError: If the frame length is wrong.
        """
        if len(frame) != self.led_count:
            raise ValueError(
                f"Frame length {len(frame)} does not match led_count {self.led_count}"
            )

        # Software brightness scaling if enabled
        if self.brightness_mode == "software":
            level = getattr(self, "_soft_brightness", 255)
            frame = [self._apply_software_brightness(c, level) for c in frame]

        # Push pixel data
        for i, c in enumerate(frame):
            self.strip.setPixelColor(i, c)
        self.strip.show()

    def display_error(self, red_blinks: int, amber_blinks: int) -> None:
        """Blocking visual error code (red and amber blink counts).

        Args:
            red_blinks: Number of red blinks.
            amber_blinks: Number of amber blinks after red.
        """
        # Define packed colors
        RED = Color(255, 0, 0)
        AMBER = Color(255, 191, 0)
        OFF = Color(0, 0, 0)

        def _blink(color: int, count: int, interval: float = 0.5) -> None:
            for _ in range(count):
                for i in range(self.led_count):
                    self.strip.setPixelColor(i, color)
                self.strip.show()
                time.sleep(interval)
                for i in range(self.led_count):
                    self.strip.setPixelColor(i, OFF)
                self.strip.show()
                time.sleep(interval)

        # Blink red, then amber, then pause and repeat once
        _blink(RED, red_blinks)
        time.sleep(0.5)
        _blink(AMBER, amber_blinks)
        time.sleep(1.0)