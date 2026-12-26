from flow.presentation.design.scale import next_scale, normalize_scale, scaled
from flow.presentation.design.stylesheet import build_stylesheet
from flow.presentation.design.tokens import DARK


def test_scale_steps_and_pixel_scaling() -> None:
    assert normalize_scale(123) == 125
    assert next_scale(100, 1) == 110
    assert next_scale(100, -1) == 90
    assert next_scale(200, 1) == 200
    assert next_scale(80, -1) == 80
    assert scaled(16, 100) == 16
    assert scaled(16, 125) == 20


def test_stylesheet_uses_nunito_sans_and_grows_with_scale() -> None:
    default = build_stylesheet(DARK, 100)
    larger = build_stylesheet(DARK, 150)
    assert 'font-family: "Nunito Sans"' in default
    assert "font-size: 16px" in default
    assert "font-size: 24px" in larger
    assert "cdn" not in default.lower()
