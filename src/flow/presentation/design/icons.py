"""Load the bundled Lucide icons in theme colors."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

# Readable on both themes, so static glyphs need no reload when the theme changes.
NEUTRAL_GLYPH = "#7f899b"

_PIXEL_RATIOS = (1, 2, 3)


def icon_path(name: str) -> Path:
    """Return the bundled SVG file for ``name``."""
    return Path(__file__).resolve().parents[1] / "assets" / "icons" / f"{name}.svg"


@lru_cache(maxsize=256)
def icon(name: str, color: str, size: int, gap: int = 0) -> QIcon:
    """Return ``name`` drawn in ``color``, with ``gap`` empty pixels before a label."""
    source = icon_path(name).read_text(encoding="utf-8").replace("currentColor", color)
    renderer = QSvgRenderer(QByteArray(source.encode("utf-8")))
    result = QIcon()
    for ratio in _PIXEL_RATIOS:
        pixels = size * ratio
        pixmap = QPixmap(pixels + gap * ratio, pixels)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        renderer.render(painter, QRectF(0, 0, pixels, pixels))
        painter.end()
        # Reuse the drawing when a row is selected so the style does not tint it.
        result.addPixmap(pixmap, QIcon.Mode.Normal)
        result.addPixmap(pixmap, QIcon.Mode.Selected)
    return result
