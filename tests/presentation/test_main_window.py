import sqlite3
from datetime import date
from pathlib import Path

import pytest
from PySide6.QtCore import QDate
from PySide6.QtGui import QPalette, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDateEdit,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QWidget,
)
from pytestqt.qtbot import QtBot

from flow.application.accounts.commands import CreateAccountCommand
from flow.application.accounts.use_cases import AccountService
from flow.application.settings.use_cases import SettingsService
from flow.application.transactions.commands import RecordExpenseCommand
from flow.application.transactions.use_cases import TransactionService
from flow.bootstrap import create_application
from flow.core.clock import SystemClock
from flow.domain.accounts import AccountType
from flow.infrastructure.database.connection import close, connect
from flow.infrastructure.database.factory import sqlite_uow_factory
from flow.infrastructure.database.migrations.runner import apply_migrations
from flow.presentation.application.theme import apply_theme, current_tokens
from flow.presentation.application.window import MainWindow
from flow.presentation.context import AppContext
from flow.presentation.design.scale import current_scale


@pytest.mark.ui
def test_main_window_shows_navigation_shell(qtbot: QtBot, tmp_path: Path) -> None:
    application = create_application(["flow"])
    assert application.applicationName() == "flow"

    connection, window, _context = build_window(tmp_path)
    try:
        qtbot.addWidget(window)
        window.show()

        assert window.windowTitle() == "flow"
        assert window.minimumWidth() >= 800
        status_bar = window.statusBar()
        assert status_bar is not None
        assert "Ready" in status_bar.currentMessage()
        assert window.findChild(QPushButton, "navOverview") is not None
        assert window.findChild(QPushButton, "navAccounts") is not None
        assert window.findChild(QPushButton, "navTransactions") is not None
        overview = window.findChild(QWidget, "pageOverview")
        assert overview is not None
        empty = overview.findChild(QLabel, "emptyTitle")
        assert empty is not None
        assert empty.text() == "Start with an account"
        assert window.findChild(QWidget, "overviewTotal") is None
        assert window.findChild(QLineEdit, "globalSearch") is not None
        assert window.findChild(QPushButton, "collapseSidebar") is not None
    finally:
        close(connection)


@pytest.mark.ui
def test_application_defaults_to_dark_mode(qtbot: QtBot, tmp_path: Path) -> None:
    application = create_application(["flow"])
    window_color = application.palette().color(QPalette.ColorRole.Window)
    text_color = application.palette().color(QPalette.ColorRole.WindowText)

    connection, window, _context = build_window(tmp_path)
    try:
        qtbot.addWidget(window)
        window.show()
        screenshot = window.grab().toImage()
        background = screenshot.pixelColor(12, 12)

        assert window_color.lightness() < 80
        assert text_color.lightness() > 180
        assert background.lightness() < 80
    finally:
        close(connection)


@pytest.mark.ui
def test_accounts_and_transactions_appear_in_the_shell(qtbot: QtBot, tmp_path: Path) -> None:
    create_application(["flow"])
    connection, window, context = build_window(tmp_path)
    try:
        qtbot.addWidget(window)
        window.show()
        account = context.accounts.create(
            CreateAccountCommand(
                name="Cash",
                account_type=AccountType.CASH,
                currency_code="USD",
                opening_balance_major="100.00",
            )
        )
        context.transactions.record_expense(
            RecordExpenseCommand(
                account_id=str(account.id),
                amount_major="12.50",
                occurred_on=date(2026, 3, 3),
                description="Groceries",
            )
        )
        window.show_page("accounts")
        accounts = window.findChild(QTableWidget, "tableAccounts")
        assert accounts is not None
        assert accounts.rowCount() == 1
        assert accounts.item(0, 0) is not None
        assert accounts.item(0, 0).text() == "Cash"
        assert accounts.item(0, 3) is not None
        assert accounts.item(0, 3).text() == "87.50 USD"

        window.show_page("transactions")
        transactions = window.findChild(QTableWidget, "tableTransactions")
        assert transactions is not None
        assert transactions.rowCount() == 1
        assert transactions.item(0, 3) is not None
        assert transactions.item(0, 3).text() == "Groceries"
        assert transactions.item(0, 0) is not None
        assert transactions.item(0, 0).text() == "03 Mar 2026"
        assert transactions.item(0, 4) is not None
        assert transactions.item(0, 4).text() == "12.50 USD"

        window._transactions._all_dates.setChecked(False)
        start = window.findChild(QDateEdit, "transactionStart")
        end = window.findChild(QDateEdit, "transactionEnd")
        assert start is not None
        assert end is not None
        start.setDate(QDate(2026, 4, 1))
        end.setDate(QDate(2026, 4, 30))
        assert transactions.rowCount() == 0
        heading = window._transactions.findChild(QLabel, "emptyTitle")
        assert heading is not None
        assert heading.text() == "No matching transactions"

        window._transactions._all_dates.setChecked(True)
        assert transactions.rowCount() == 1
    finally:
        close(connection)


@pytest.mark.ui
def test_account_dialog_keeps_invalid_input_open(qtbot: QtBot, tmp_path: Path) -> None:
    from flow.presentation.dialogs.account_dialog import AccountDialog

    create_application(["flow"])
    connection, window, _context = build_window(tmp_path)
    try:
        qtbot.addWidget(window)
        window.show()
        dialog = AccountDialog(window, default_currency="USD")
        qtbot.addWidget(dialog)
        dialog.show()
        name = dialog.findChild(QLineEdit, "accountName")
        assert name is not None
        name.setText("")
        dialog.accept()
        assert dialog.isVisible()
        error = dialog.findChild(QLabel, "formError")
        assert error is not None
        assert error.isVisible()
        assert error.text() == "Enter an account name."
    finally:
        close(connection)


@pytest.mark.ui
def test_sidebar_collapses(qtbot: QtBot, tmp_path: Path) -> None:
    create_application(["flow"])
    connection, window, _context = build_window(tmp_path)
    try:
        qtbot.addWidget(window)
        window.resize(1280, 840)
        window.show()
        sidebar = window.findChild(QWidget, "sidebar")
        assert sidebar is not None
        assert sidebar.width() == 232
        window.toggle_sidebar()
        assert sidebar.width() == 76
        nav = window.findChild(QPushButton, "navOverview")
        assert nav is not None
        assert nav.text() == "O"
    finally:
        close(connection)


@pytest.mark.ui
def test_zoom_shortcuts_scale_the_whole_window(qtbot: QtBot, tmp_path: Path) -> None:
    application = create_application(["flow"])
    connection, window, context = build_window(tmp_path)
    try:
        qtbot.addWidget(window)
        window.resize(1280, 840)
        window.show()

        sequences = {
            sequence.toString()
            for shortcut in window.findChildren(QShortcut)
            for sequence in list(shortcut.keys())
        }
        assert "Ctrl+=" in sequences or "Ctrl++" in sequences
        assert "Ctrl+Shift+=" in sequences or "Ctrl+Shift++" in sequences
        assert "Ctrl+-" in sequences
        assert "Ctrl+0" in sequences

        assert current_scale() == 100
        assert application.font().pixelSize() == 16
        sidebar = window.findChild(QWidget, "sidebar")
        assert sidebar is not None
        assert sidebar.width() == 232

        window.zoom_in()
        assert current_scale() == 110
        assert context.settings.ui_scale() == 110
        assert application.font().pixelSize() == 18
        assert "font-size: 18px" in application.styleSheet()
        assert sidebar.width() == 255

        window.zoom_reset()
        assert current_scale() == 100
        window.zoom_out()
        assert current_scale() == 90
        scale_select = window.findChild(QComboBox, "scaleSelect")
        assert scale_select is not None
        assert scale_select.currentData() == 90
        assert "https://" not in application.styleSheet()
    finally:
        close(connection)


@pytest.mark.ui
def test_narrow_window_collapses_the_sidebar(qtbot: QtBot, tmp_path: Path) -> None:
    create_application(["flow"])
    connection, window, _context = build_window(tmp_path)
    try:
        qtbot.addWidget(window)
        window.resize(1280, 840)
        window.show()
        sidebar = window.findChild(QWidget, "sidebar")
        assert sidebar is not None
        assert sidebar.width() == 232

        window.resize(820, 640)
        qtbot.wait(50)
        assert sidebar.width() == 76

        window.resize(1280, 840)
        qtbot.wait(50)
        assert sidebar.width() == 232
    finally:
        close(connection)


def build_window(tmp_path: Path) -> tuple[sqlite3.Connection, MainWindow, AppContext]:
    connection = connect(tmp_path / "flow.db")
    apply_migrations(connection)
    factory = sqlite_uow_factory(connection)
    clock = SystemClock()
    settings = SettingsService(factory)
    application = QApplication.instance()
    window_holder: list[MainWindow] = []
    if isinstance(application, QApplication):
        apply_theme(application, settings.theme(), settings.ui_scale())

    def reapply(mode: str) -> None:
        current = QApplication.instance()
        if isinstance(current, QApplication):
            apply_theme(current, mode)
        if window_holder:
            window_holder[0].apply_scale()

    def reapply_scale(scale: int) -> None:
        current = QApplication.instance()
        if isinstance(current, QApplication):
            apply_theme(current, settings.theme(), scale)
        if window_holder:
            window_holder[0].apply_scale()

    context = AppContext(
        accounts=AccountService(factory, clock),
        transactions=TransactionService(factory, clock),
        settings=settings,
        apply_theme=reapply,
        apply_scale=reapply_scale,
        theme_tokens=current_tokens,
    )
    window = MainWindow(context)
    window_holder.append(window)
    return connection, window, context
