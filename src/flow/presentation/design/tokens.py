"""Centralized visual tokens for light and dark themes."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ThemeTokens:
    """Colors, type, and spacing for one theme."""

    name: str
    background: str
    sidebar: str
    surface: str
    surface_alt: str
    border: str
    text: str
    text_muted: str
    accent: str
    accent_text: str
    accent_hover: str
    accent_soft: str
    success: str
    danger: str
    warning: str
    input: str
    hover: str
    selection: str
    focus: str
    overlay: str
    overlay_text: str


DARK = ThemeTokens(
    name="dark",
    background="#151922",
    sidebar="#10141b",
    surface="#1c212c",
    surface_alt="#262d3a",
    border="#2c3442",
    text="#e9ecf2",
    text_muted="#9ba5b7",
    accent="#3a6fe0",
    accent_text="#ffffff",
    accent_hover="#3262cc",
    accent_soft="#8db4ff",
    success="#4fd394",
    danger="#ff8a8f",
    warning="#e6b450",
    input="#181d27",
    hover="#232a37",
    selection="#24324f",
    focus="#8db4ff",
    overlay="#e9ecf2",
    overlay_text="#151922",
)

LIGHT = ThemeTokens(
    name="light",
    background="#f5f7fa",
    sidebar="#ebeff5",
    surface="#ffffff",
    surface_alt="#edf0f5",
    border="#dde2ea",
    text="#171c26",
    text_muted="#586274",
    accent="#2b5fd3",
    accent_text="#ffffff",
    accent_hover="#214fb5",
    accent_soft="#2b5fd3",
    success="#18794a",
    danger="#bf343e",
    warning="#8a5d0c",
    input="#ffffff",
    hover="#e1e7f0",
    selection="#dde8ff",
    focus="#2b5fd3",
    overlay="#1d2430",
    overlay_text="#ffffff",
)
