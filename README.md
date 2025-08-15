# WS2812B Ring Engine – Raspberry Pi 3 (30 FPS)

This project drives a circular ring of WS2812B LEDs from a Raspberry Pi 3 at a stable 30 FPS. It cleanly separates responsibilities:

- **Renderer**: pushes frames to hardware; only animates error blinks.
- **Patterns**: generate per-frame color arrays (no hardware access).
- **Engine**: clocks the loop, applies brightness updates, and runs a playlist.
- **BrightnessController**: thread-safe live brightness adjustment (0–255) with optional ramping.

## Features
- 30 FPS stable timing
- `.ini` configuration
- Live brightness changes at frame boundaries
- Pluggable patterns (3 included): Rotating Chase, Gradient Cycle, Color Pulse
- Visual error codes (red/amber blink counts)

## Hardware & Library
- Raspberry Pi 3
- WS2812B (aka NeoPixel) LEDs
- Library: `rpi_ws281x`

> **Note:** Pin 18 (PWM) is used by default. Ensure your power and ground are solid; do **not** power LEDs from the Pi’s 5V pin for large strips.

## Installation
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt