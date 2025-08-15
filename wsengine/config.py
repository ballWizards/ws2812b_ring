"""Configuration loading for the WS2812B ring engine.

Reads `.ini` files using `configparser` and exposes strongly-typed dataclasses
for LED and brightness settings.
"""
from __future__ import annotations

from dataclasses import dataclass
import configparser
from pathlib import Path


@dataclass
class LedConfig:
    """WS2812B hardware parameters."""

    led_count: int
    pin: int
    frequency: int
    dma_channel: int
    inversion: bool
    brightness: int
    channel: int


@dataclass
class BrightnessConfig:
    """Runtime brightness behavior parameters."""

    brightness_mode: str  # "hardware" or "software"
    default_brightness: int
    min_brightness: int
    max_brightness: int
    ramp_ms: int
    apply_gamma: bool
    gamma: float


@dataclass
class Config:
    """Aggregate config for the engine."""

    led: LedConfig
    brightness: BrightnessConfig

    @staticmethod
    def from_ini(path: str | Path) -> "Config":
        """Load configuration from an INI file.

        Args:
            path: Path to the `.ini` file.
        Returns:
            Config: Fully-populated configuration object.
        """
        cp = configparser.ConfigParser()
        if not cp.read(path):
            raise FileNotFoundError(f"Config file not found or unreadable: {path}")

        led = LedConfig(
            led_count=cp.getint("led", "led_count"),
            pin=cp.getint("led", "pin"),
            frequency=cp.getint("led", "frequency"),
            dma_channel=cp.getint("led", "dma_channel"),
            inversion=cp.getboolean("led", "inversion"),
            brightness=cp.getint("led", "brightness"),
            channel=cp.getint("led", "channel"),
        )

        brightness = BrightnessConfig(
            brightness_mode=cp.get("brightness", "brightness_mode", fallback="hardware").lower(),
            default_brightness=cp.getint("brightness", "default_brightness", fallback=led.brightness),
            min_brightness=cp.getint("brightness", "min_brightness", fallback=0),
            max_brightness=cp.getint("brightness", "max_brightness", fallback=255),
            ramp_ms=cp.getint("brightness", "ramp_ms", fallback=0),
            apply_gamma=cp.getboolean("brightness", "apply_gamma", fallback=False),
            gamma=cp.getfloat("brightness", "gamma", fallback=2.2),
        )

        # Sanity clamps
        brightness.default_brightness = max(
            brightness.min_brightness,
            min(brightness.default_brightness, brightness.max_brightness),
        )

        return Config(led=led, brightness=brightness)