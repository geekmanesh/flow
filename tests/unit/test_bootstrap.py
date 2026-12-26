from PySide6.QtGui import QFontDatabase, QPalette

from flow import __version__
from flow.bootstrap import create_application
from flow.presentation.design.fonts import FONT_FAMILY, font_paths


def test_create_application_sets_identity() -> None:
    application = create_application(["flow-test"])
    assert application.applicationName() == "flow"
    assert application.organizationName() == "flow"
    assert application.applicationVersion() == __version__


def test_create_application_uses_dark_mode() -> None:
    application = create_application(["flow-test"])
    window_color = application.palette().color(QPalette.ColorRole.Window)
    text_color = application.palette().color(QPalette.ColorRole.WindowText)
    assert window_color.lightness() < 80
    assert text_color.lightness() > 180


def test_create_application_loads_bundled_nunito_sans() -> None:
    application = create_application(["flow-test"])
    assert all(path.is_file() for path in font_paths())
    assert FONT_FAMILY in QFontDatabase.families()
    assert application.font().family() == FONT_FAMILY
    assert application.font().pixelSize() >= 16
    assert FONT_FAMILY in application.styleSheet()
    assert "fonts.googleapis.com" not in application.styleSheet()
