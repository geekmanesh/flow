from PySide6.QtGui import QPalette

from flow import __version__
from flow.bootstrap import create_application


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
