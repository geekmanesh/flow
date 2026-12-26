"""Load the bundled Nunito Sans family from local files."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QFont, QFontDatabase

from flow.presentation.design.scale import scaled

FONT_FAMILY = "Nunito Sans"
FONT_FILES = (
    "NunitoSans-Regular.ttf",
    "NunitoSans-Medium.ttf",
    "NunitoSans-SemiBold.ttf",
    "NunitoSans-Bold.ttf",
    "NunitoSans-ExtraBold.ttf",
)
BASE_FONT_PIXELS = 16

_LOADED = False


def font_directory() -> Path:
    """Return the directory that holds the bundled font files."""
    return Path(__file__).resolve().parents[1] / "assets" / "fonts"


def font_paths() -> tuple[Path, ...]:
    """Return the bundled font files in load order."""
    directory = font_directory()
    return tuple(directory / name for name in FONT_FILES)


def load_application_fonts() -> str:
    """Register Nunito Sans with Qt and return the family name."""
    global _LOADED
    if _LOADED:
        return FONT_FAMILY

    loaded_families: set[str] = set()
    for path in font_paths():
        if not path.is_file():
            raise FileNotFoundError(f"Bundled font is missing: {path}")
        font_id = QFontDatabase.addApplicationFont(str(path))
        if font_id < 0:
            raise RuntimeError(f"Could not load bundled font: {path}")
        loaded_families.update(QFontDatabase.applicationFontFamilies(font_id))

    if FONT_FAMILY not in loaded_families:
        raise RuntimeError("Nunito Sans did not register with Qt.")
    _LOADED = True
    return FONT_FAMILY


def application_font(scale: int) -> QFont:
    """Return the default UI font for ``scale``."""
    font = QFont(FONT_FAMILY)
    font.setPixelSize(scaled(BASE_FONT_PIXELS, scale))
    font.setWeight(QFont.Weight.Medium)
    font.setStyleHint(QFont.StyleHint.SansSerif)
    font.setHintingPreference(QFont.HintingPreference.PreferFullHinting)
    return font
