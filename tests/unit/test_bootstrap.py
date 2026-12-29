import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QFontDatabase, QGuiApplication, QPalette
from PySide6.QtWidgets import QMessageBox

from flow import __version__
from flow.bootstrap import create_application, run
from flow.infrastructure.paths import database_path
from flow.presentation.application.theme import apply_theme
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


def test_unreadable_database_shows_an_error(monkeypatch: pytest.MonkeyPatch) -> None:
    messages: list[str] = []
    monkeypatch.setattr(QMessageBox, "critical", lambda *args: messages.append(args[2]))
    database_path().write_bytes(b"not a database" * 100)
    assert run(["flow-test"]) == 1
    assert len(messages) == 1
    assert messages[0].startswith("flow could not start.")


def test_system_theme_drops_the_forced_scheme() -> None:
    class Hints:
        """Models Qt: an explicit scheme hides the desktop's own preference."""

        forced: Qt.ColorScheme | None = None

        def colorScheme(self) -> Qt.ColorScheme:
            return self.forced or Qt.ColorScheme.Light

        def setColorScheme(self, scheme: Qt.ColorScheme) -> None:
            self.forced = scheme

        def unsetColorScheme(self) -> None:
            self.forced = None

    application = create_application(["flow-test"])
    hints = Hints()
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(QGuiApplication, "styleHints", lambda *_args: hints)
        apply_theme(application, "dark")
        assert apply_theme(application, "system").name == "light"
    apply_theme(application, "dark")
