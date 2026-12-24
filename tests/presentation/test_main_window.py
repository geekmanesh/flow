import pytest
from pytestqt.qtbot import QtBot

from flow.bootstrap import create_application
from flow.presentation.application.window import MainWindow


@pytest.mark.ui
def test_main_window_shows_product_identity(qtbot: QtBot) -> None:
    application = create_application(["flow"])
    assert application.applicationName() == "flow"

    window = MainWindow()
    qtbot.addWidget(window)
    window.show()

    assert window.windowTitle() == "flow"
    assert window.minimumWidth() >= 960
    status_bar = window.statusBar()
    assert status_bar is not None
    assert status_bar.currentMessage() == "Ready"
