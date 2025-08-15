"""Thread-safe, ramped brightness controller.

Holds a shared brightness value (0–255) that may be updated by any input
adapter. The Engine polls this controller each frame and applies changes to the
Renderer. Optionally ramps transitions over `ramp_ms` and supports a gamma flag
for software brightness mode.
"""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass


@dataclass
class _State:
    """Internal state of the BrightnessController (not for external use)."""

    current: int
    target: int
    min_brightness: int
    max_brightness: int
    ramp_ms: int
    apply_gamma: bool
    gamma: float
    brightness_mode: str
    last_update_s: float


class BrightnessController:
    """Singleton-ish brightness state with optional ramping.

    Usage:
        BrightnessController.initialize(...)
        BrightnessController.set(200)
        value_or_none = BrightnessController.tick(dt_ms)
    """

    _lock = threading.RLock()
    _state: _State | None = None

    @classmethod
    def initialize(
        cls,
        *,
        default_brightness: int,
        min_brightness: int,
        max_brightness: int,
        ramp_ms: int,
        apply_gamma: bool,
        gamma: float,
        brightness_mode: str,
    ) -> None:
        """Initialize the shared brightness controller.

        Args:
            default_brightness: Startup brightness (0–255).
            min_brightness: Lower bound.
            max_brightness: Upper bound.
            ramp_ms: Ramp duration in milliseconds (0 = immediate).
            apply_gamma: Whether to enable a gamma curve (software mode only).
            gamma: Gamma exponent.
            brightness_mode: "hardware" or "software" (informational here).
        """
        with cls._lock:
            now = time.perf_counter()
            db = int(max(min_brightness, min(default_brightness, max_brightness)))
            cls._state = _State(
                current=db,
                target=db,
                min_brightness=min_brightness,
                max_brightness=max_brightness,
                ramp_ms=ramp_ms,
                apply_gamma=apply_gamma,
                gamma=gamma,
                brightness_mode=brightness_mode,
                last_update_s=now,
            )

    @classmethod
    def _require_state(cls) -> _State:
        if cls._state is None:
            raise RuntimeError("BrightnessController not initialized")
        return cls._state

    @classmethod
    def get_current(cls) -> int:
        """Return the current effective brightness (0–255)."""
        with cls._lock:
            return cls._require_state().current

    @classmethod
    def set(cls, value: int) -> None:
        """Set a new target brightness (clamped).

        Args:
            value: Desired brightness 0–255.
        """
        with cls._lock:
            st = cls._require_state()
            st.target = int(max(st.min_brightness, min(value, st.max_brightness)))
            st.last_update_s = time.perf_counter()

    @classmethod
    def set_immediate(cls, value: int) -> None:
        """Immediately jump to a brightness, bypassing ramp."""
        with cls._lock:
            st = cls._require_state()
            v = int(max(st.min_brightness, min(value, st.max_brightness)))
            st.current = v
            st.target = v
            st.last_update_s = time.perf_counter()

    @classmethod
    def tick(cls, dt_ms: int) -> int | None:
        """Advance toward the target brightness; return new value if changed.

        Args:
            dt_ms: Delta time since last frame (milliseconds).
        Returns:
            Optional[int]: New current brightness if it changed, else None.
        """
        with cls._lock:
            st = cls._require_state()
            if st.current == st.target:
                return None
            if st.ramp_ms <= 0:
                st.current = st.target
                return st.current
            # Compute step size based on ramp duration
            diff = st.target - st.current
            step = max(1, abs(diff) * dt_ms // st.ramp_ms)
            if diff > 0:
                st.current = min(st.target, st.current + step)
            else:
                st.current = max(st.target, st.current - step)
            return st.current