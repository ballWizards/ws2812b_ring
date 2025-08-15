"""Top-level package for the WS2812B Ring Engine.

This package provides a clean separation between configuration, brightness
control, rendering hardware access, the frame engine, and pluggable patterns.
"""
__all__ = [
    "config",
    "brightness",
    "palette",
    "renderer",
    "engine",
    "patterns",
    "playlist_generator",
]