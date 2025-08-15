"""Engine: orchestrates 30 FPS timing and playlist progression.

The Engine polls the BrightnessController each frame, updates the Renderer’s
brightness as needed, fetches the next frame from the active pattern, and
renders it.
"""
from __future__ import annotations

import time
from typing import List, Sequence, Tuple

from .brightness import BrightnessController
from .palette import Palette
from .renderer import Renderer
from .patterns.base import DefaultPattern

FrameTuple = Tuple[DefaultPattern, int, Palette]


class Engine:
    """Main animation engine running at ~30 FPS."""

    def __init__(self, *, renderer: Renderer, playlist: Sequence[FrameTuple]) -> None:
        """Create an Engine.

        Args:
            renderer: Hardware renderer.
            playlist: Sequence of (pattern, duration_seconds, palette).
        """
        self.renderer = renderer
        self._playlist: List[FrameTuple] = list(playlist)
        self._running = False

    def set_playlist(self, playlist: Sequence[FrameTuple]) -> None:
        """Queue a new playlist to replace the current one **after it finishes**."""
        self._next_playlist = list(playlist)

    def stop(self) -> None:
        """Stop the engine loop on next iteration."""
        self._running = False

    def run(self) -> None:
        """Start the engine loop (blocks forever until `stop()` or KeyboardInterrupt)."""
        FRAME_INTERVAL_S = 1.0 / 30.0  # 30 FPS
        self._running = True

        while self._running:
            # Iterate through the entire playlist
            for pattern, duration_s, palette in list(self._playlist):
                start_s = time.perf_counter()
                elapsed_s = 0.0

                # Ensure pattern has the right colors (idempotent)
                pattern.set_colors(palette.colors)

                while self._running and elapsed_s < duration_s:
                    frame_start_s = time.perf_counter()

                    # 1) Brightness step: advance toward target and apply if changed
                    updated = BrightnessController.tick(int(FRAME_INTERVAL_S * 1000))
                    if updated is not None:
                        self.renderer.set_brightness(updated)

                    # 2) Get frame from pattern
                    frame = pattern.get_next_array()

                    # 3) Render
                    self.renderer.render_frame(frame)

                    # 4) Sleep remainder to honor 30 FPS
                    frame_elapsed_s = time.perf_counter() - frame_start_s
                    sleep_s = max(0.0, FRAME_INTERVAL_S - frame_elapsed_s)
                    time.sleep(sleep_s)

                    # 5) Update elapsed for this pattern
                    elapsed_s = time.perf_counter() - start_s

            # If a new playlist was queued, swap now; else loop again
            if hasattr(self, "_next_playlist"):
                self._playlist = getattr(self, "_next_playlist")
                delattr(self, "_next_playlist")