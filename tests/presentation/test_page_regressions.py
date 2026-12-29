"""Regression tests for page state that must survive refreshes."""

from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pytest
from PySide6.QtWidgets import QFrame, QLabel, QPushButton
from pytestqt.qtbot import QtBot
from test_main_window import build_window

from flow.application.accounts.commands import CreateAccountCommand
from flow.application.transactions.commands import RecordExpenseCommand
from flow.bootstrap import create_application
from flow.domain.accounts import AccountType
from flow.infrastructure.database.connection import close
from flow.presentation.application.window import MainWindow
from flow.presentation.context import AppContext
from flow.presentation.dialogs.account_dialog import AccountDialog
from flow.presentation.dialogs.details import TransactionDetailsDialog
from flow.presentation.dialogs.transaction_dialog import TransactionDialog

pytestmark = pytest.mark.ui

Shell = tuple[MainWindow, AppContext]


@pytest.fixture
def shell(qtbot: QtBot, tmp_path: Path) -> Iterator[Shell]:
    create_application(["flow"])
    connection, window, context = build_window(tmp_path)
    qtbot.addWidget(window)
    window.resize(1280, 840)
    window.show()
    yield window, context
    close(connection)


def _account(context: AppContext, name: str) -> str:
    command = CreateAccountCommand(name, AccountType.CASH, "USD", "100.00")
    return str(context.accounts.create(command).id)


def _expense(context: AppContext, account_id: str, day: int, description: str) -> None:
    context.transactions.record_expense(
        RecordExpenseCommand(account_id, "10.00", date(2026, 3, day), description)
    )


def test_archiving_every_account_keeps_restore_reachable(shell: Shell) -> None:
    window, context = shell
    account_id = _account(context, "Cash")
    context.accounts.archive(account_id)
    window.show_page("accounts")
    page = window._accounts
    assert page._show_archived.isVisible()

    page._show_archived.setChecked(True)
    page._table.selectRow(0)
    page._restore.click()
    assert not context.accounts.get(account_id).archived


def test_selection_follows_the_transaction(shell: Shell) -> None:
    window, context = shell
    account_id = _account(context, "Cash")
    _expense(context, account_id, 1, "First")
    _expense(context, account_id, 2, "Second")
    window.show_page("transactions")
    page = window._transactions
    page._table.selectRow(0)

    _expense(context, account_id, 3, "Third")
    page.refresh()
    selected = page._selected()
    assert selected is not None
    assert selected.description == "Second"
    assert page._table.currentRow() == 1

    page.set_search("First")
    assert page._selected() is None
    assert not page._void.isEnabled()


def test_selection_follows_the_account(shell: Shell) -> None:
    window, context = shell
    _account(context, "Cash")
    window.show_page("accounts")
    page = window._accounts
    page._table.selectRow(0)
    _account(context, "Bank")
    page.refresh()
    selected = page._selected()
    assert selected is not None
    assert selected.name == "Cash"


def test_void_confirmation_names_the_transaction(
    shell: Shell, monkeypatch: pytest.MonkeyPatch
) -> None:
    window, context = shell
    _expense(context, _account(context, "Cash"), 3, "Groceries")
    window.show_page("transactions")
    messages: list[str] = []

    def decline(_parent: object, _title: str, message: str) -> bool:
        messages.append(message)
        return False

    monkeypatch.setattr("flow.presentation.pages.transactions.confirm", decline)
    window._transactions._table.selectRow(0)
    window._transactions.void_selected()
    assert "expense of 10.00 USD on 03 Mar 2026 (Groceries)" in messages[0]


def test_emptying_global_search_clears_page_filters(shell: Shell) -> None:
    window, context = shell
    _expense(context, _account(context, "Cash"), 3, "Groceries")
    window._search.setText("Groceries")
    window._run_search()
    assert window._accounts._rows == []

    window._search.clear()
    assert len(window._accounts._rows) == 1
    assert len(window._transactions._rows) == 1


def test_emptying_global_search_keeps_a_page_filter_typed_later(shell: Shell) -> None:
    window, _context = shell
    window._search.setText("Groceries")
    window._run_search()
    window._accounts.set_search("Bank")
    window._search.clear()
    assert window._accounts.search_text() == "Bank"
    assert window._transactions.search_text() == ""


def test_sidebar_opened_in_a_narrow_window_stays_open(shell: Shell, qtbot: QtBot) -> None:
    window, _context = shell
    window.resize(900, 640)
    qtbot.wait(50)
    assert window._collapsed
    window.toggle_sidebar()
    window.show_page("accounts")
    window.resize(880, 640)
    qtbot.wait(50)
    assert not window._collapsed


def test_dialogs_accept_grouped_and_reject_huge_amounts(shell: Shell) -> None:
    window, context = shell
    _account(context, "Cash")
    dialog = TransactionDialog(window, accounts=context.accounts.list())
    dialog._amount.setText("1e30")
    dialog.accept()
    assert dialog._error.text() == "Monetary amount is too large."
    dialog._amount.setText("1,500.00")
    dialog.accept()
    assert dialog.result() == TransactionDialog.DialogCode.Accepted
    assert dialog.expense_command().amount_major == "1500.00"

    account_dialog = AccountDialog(window, default_currency="USD")
    account_dialog._opening.setText("2,000.00")
    assert account_dialog.create_command().opening_balance_major == "2000.00"


def test_default_currency_leads_the_overview(shell: Shell) -> None:
    window, context = shell
    for name, code in (("Cash", "USD"), ("Bank", "USD"), ("Travel", "EUR")):
        context.accounts.create(CreateAccountCommand(name, AccountType.CASH, code, "10.00"))
    context.settings.set_default_currency("EUR")
    window.refresh()
    lead = window.findChild(QFrame, "leadCard")
    assert lead is not None
    assert lead.findChild(QLabel, "overviewTotalEUR") is not None

    context.settings.set_default_currency("KWD")
    window.refresh()
    lead = window._overview._metric_cards[0]
    assert lead.findChild(QLabel, "overviewTotalUSD") is not None


def test_enter_in_details_closes_instead_of_voiding(shell: Shell, qtbot: QtBot) -> None:
    window, context = shell
    _expense(context, _account(context, "Cash"), 3, "Groceries")
    dialog = TransactionDetailsDialog(
        window, transaction=context.transactions.history()[0], account_label="Cash"
    )
    qtbot.addWidget(dialog)
    dialog.show()
    defaults = [button for button in dialog.findChildren(QPushButton) if button.isDefault()]
    assert len(defaults) == 1
    assert dialog.focusWidget() is defaults[0]
    defaults[0].click()
    assert not dialog.void_requested
    assert not dialog.edit_requested
