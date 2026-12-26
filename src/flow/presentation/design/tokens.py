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
    success: str
    danger: str
    warning: str
    input: str
    hover: str
    selection: str
    focus: str
    overlay: str


DARK = ThemeTokens(
    name="dark",
    background="#121417",
    sidebar="#0e1013",
    surface="#1a1d22",
    surface_alt="#22262c",
    border="#2c3138",
    text="#e8eaed",
    text_muted="#9aa0a6",
    accent="#6ea8fe",
    accent_text="#0b1220",
    success="#3dd68c",
    danger="#f07178",
    warning="#e6b450",
    input="#16191e",
    hover="#262b32",
    selection="#243044",
    focus="#8bb8ff",
    overlay="#0b0d10",
)

LIGHT = ThemeTokens(
    name="light",
    background="#f3f5f7",
    sidebar="#ffffff",
    surface="#ffffff",
    surface_alt="#f7f8fa",
    border="#e1e5ea",
    text="#1b1f24",
    text_muted="#5f6770",
    accent="#2f6fed",
    accent_text="#ffffff",
    success="#1f8f57",
    danger="#c43c45",
    warning="#9a6b12",
    input="#ffffff",
    hover="#eef2f6",
    selection="#e4edff",
    focus="#2f6fed",
    overlay="#1b1f24",
)
