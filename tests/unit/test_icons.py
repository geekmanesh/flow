import re

import pytest

from flow.bootstrap import create_application
from flow.presentation.components.glyphs import _ACCOUNT_ICONS, _TRANSACTION_ICONS
from flow.presentation.design.icons import icon, icon_path
from flow.presentation.design.stylesheet import build_stylesheet
from flow.presentation.design.tokens import DARK, LIGHT, ThemeTokens


def test_every_domain_icon_is_bundled_and_draws() -> None:
    create_application(["flow-test"])
    for name in {*_ACCOUNT_ICONS.values(), *_TRANSACTION_ICONS.values()}:
        image = icon(name, "#ff0000", 18).pixmap(18, 18).toImage()
        assert any(
            image.pixelColor(x, y).alpha() for x in range(image.width()) for y in range(18)
        ), name


def test_icon_license_and_stylesheet_images_are_bundled() -> None:
    assert (icon_path("plus").parent / "LICENSE.txt").is_file()
    images = re.findall(r'url\("([^"]+)"\)', build_stylesheet(DARK))
    assert images
    assert all(icon_path(path.rsplit("/", 1)[1].removesuffix(".svg")).is_file() for path in images)


def _luminance(color: str) -> float:
    channels = [int(color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
    red, green, blue = (
        value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4
        for value in channels
    )
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


@pytest.mark.parametrize("tokens", [DARK, LIGHT], ids=["dark", "light"])
def test_text_colors_meet_contrast(tokens: ThemeTokens) -> None:
    pairs = (
        (tokens.text_muted, tokens.background),
        (tokens.text_muted, tokens.sidebar),
        (tokens.text_muted, tokens.surface),
        (tokens.accent_text, tokens.accent),
        (tokens.accent_text, tokens.accent_hover),
        (tokens.success, tokens.surface),
        (tokens.danger, tokens.surface),
        (tokens.overlay_text, tokens.overlay),
    )
    for foreground, background in pairs:
        light, dark = sorted((_luminance(foreground), _luminance(background)), reverse=True)
        assert (light + 0.05) / (dark + 0.05) >= 4.5, (foreground, background)
