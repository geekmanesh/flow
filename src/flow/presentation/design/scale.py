"""Whole-application UI scale helpers."""

from __future__ import annotations

from flow.application.settings.use_cases import (
    DEFAULT_UI_SCALE,
    MAX_UI_SCALE,
    MIN_UI_SCALE,
    UI_SCALE_STEPS,
)

DEFAULT_SCALE = DEFAULT_UI_SCALE
MIN_SCALE = MIN_UI_SCALE
MAX_SCALE = MAX_UI_SCALE
SCALE_STEPS = UI_SCALE_STEPS

_CURRENT_SCALE = DEFAULT_SCALE


def clamp_scale(value: int) -> int:
    """Return ``value`` limited to the supported scale range."""
    return min(MAX_SCALE, max(MIN_SCALE, value))


def normalize_scale(value: int) -> int:
    """Snap ``value`` to the nearest supported scale step."""
    clamped = clamp_scale(value)
    return min(SCALE_STEPS, key=lambda step: (abs(step - clamped), step))


def current_scale() -> int:
    """Return the scale last applied to the application."""
    return _CURRENT_SCALE


def set_current_scale(value: int) -> int:
    """Store and return the normalized application scale."""
    global _CURRENT_SCALE
    _CURRENT_SCALE = normalize_scale(value)
    return _CURRENT_SCALE


def scaled(value: float, scale: int | None = None) -> int:
    """Scale a design pixel value and keep it at least 1."""
    factor = current_scale() if scale is None else scale
    return max(1, round(value * factor / 100))


def next_scale(scale: int, direction: int) -> int:
    """Return the next scale step above or below ``scale``."""
    current = normalize_scale(scale)
    if direction > 0:
        for step in SCALE_STEPS:
            if step > current:
                return step
        return SCALE_STEPS[-1]
    for step in reversed(SCALE_STEPS):
        if step < current:
            return step
    return SCALE_STEPS[0]
