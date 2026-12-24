import sqlite3
from datetime import date
from pathlib import Path

import pytest
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QTableWidget, QWidget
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
from flow.presentation.application.theme import apply_theme
from flow.presentation.application.window import MainWindow
from flow.presentation.context import AppContext


@pytest.mark.ui
def test_main_window_shows_navigation_shell(qtbot: QtBot, tmp_path: Path) -> None:
    application = create_application(["flow"])
    assert application.applicationName() == "flow"

    connection, window, _context = build_window(tmp_path)
    try:
        qtbot.addWidget(window)
        window.show()

        assert window.windowTitle() == "flow"
        assert window.minimumWidth() >= 960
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
    finally:
        close(connection)


def build_window(tmp_path: Path) -> tuple[sqlite3.Connection, MainWindow, AppContext]:
    connection = connect(tmp_path / "flow.db")
    apply_migrations(connection)
    factory = sqlite_uow_factory(connection)
    clock = SystemClock()
    settings = SettingsService(factory)
    application = QApplication.instance()
    if isinstance(application, QApplication):
        apply_theme(application, settings.theme())

    def reapply(mode: str) -> None:
        current = QApplication.instance()
        if isinstance(current, QApplication):
            apply_theme(current, mode)

    context = AppContext(
        accounts=AccountService(factory, clock),
        transactions=TransactionService(factory, clock),
        settings=settings,
        apply_theme=reapply,
    )
    return connection, MainWindow(context), context
