"""Main entry point for WS2812B Ring Engine.

Creates a simple playlist of three patterns and runs the engine indefinitely
at 30 FPS until interrupted by the user (Ctrl+C).
"""
from __future__ import annotations

import argparse
import signal
import sys

from wsengine.config import Config
from wsengine.engine import Engine
from wsengine.renderer import Renderer
from wsengine.brightness import BrightnessController
from wsengine.palette import Palette
from wsengine.patterns.rotating_chase import RotatingChase
from wsengine.patterns.gradient_cycle import GradientCycle
from wsengine.patterns.color_pulse import ColorPulse


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments.

    Returns:
        argparse.Namespace: Parsed arguments containing the config path.
    """
    parser = argparse.ArgumentParser(description="WS2812B ring engine")
    parser.add_argument("--config", default="default.ini", help="Path to ini file")
    return parser.parse_args()


def main() -> None:
    """Program entry point.

    Loads configuration, initializes the renderer and engine, constructs a simple
    playlist of patterns, and starts the infinite 30 FPS animation loop.
    """
    args = parse_args()

    # Load .ini configuration
    cfg = Config.from_ini(args.config)

    # Initialize shared brightness controller from config values
    BrightnessController.initialize(
        default_brightness=cfg.brightness.default_brightness,
        min_brightness=cfg.brightness.min_brightness,
        max_brightness=cfg.brightness.max_brightness,
        ramp_ms=cfg.brightness.ramp_ms,
        apply_gamma=cfg.brightness.apply_gamma,
        gamma=cfg.brightness.gamma,
        brightness_mode=cfg.brightness.brightness_mode,
    )

    # Create the low-level renderer bound to the hardware
    renderer = Renderer(cfg)

    # Build a simple playlist
    # Palettes use rpi_ws281x.Color values; the helpers in Palette do conversion if needed
    palette1 = Palette.from_rgb_tuples([(255, 0, 0), (0, 0, 255)])  # red, blue
    palette2 = Palette.from_rgb_tuples([(255, 0, 0), (0, 255, 0), (0, 0, 255)])  # RGB
    palette3 = Palette.from_rgb_tuples([(255, 165, 0)])  # orange pulse

    p1 = RotatingChase(led_count=cfg.led.led_count)
    p2 = GradientCycle(led_count=cfg.led.led_count)
    p3 = ColorPulse(led_count=cfg.led.led_count)

    # Assign colors to patterns
    p1.set_colors(palette1.colors)
    p2.set_colors(palette2.colors)
    p3.set_colors(palette3.colors)

    # Engine expects a playlist of (pattern, duration_seconds, palette)
    playlist = [
        (p1, 10, palette1),
        (p2, 10, palette2),
        (p3, 10, palette3),
    ]

    engine = Engine(renderer=renderer, playlist=playlist)

    # Graceful interrupt handling so we can clean up LED state if desired
    def _handle_sigint(signum, frame):  # noqa: ANN001 - signal handler signature
        print("\nInterrupted. Exiting...")
        engine.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, _handle_sigint)

    # Start the animation loop (never returns under normal operation)
    engine.run()


if __name__ == "__main__":
    main()