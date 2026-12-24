"""Account management page."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QHeaderView,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from flow.domain.accounts import Account
from flow.presentation.components.feedback import confirm, show_error
from flow.presentation.components.widgets import empty_state, page_header, styled_button
from flow.presentation.context import AppContext
from flow.presentation.dialogs.account_dialog import AccountDialog
from flow.presentation.formatters import account_type_label, format_money


class AccountsPage(QWidget):
    """Create, edit, archive, and restore accounts."""

    def __init__(self, context: AppContext, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._context = context
        self.setObjectName("pageAccounts")
        self._changed: Callable[[], None] | None = None

        self._create = styled_button("New account", "newAccount", kind="primary")
        header = page_header("Accounts", "Each account keeps one currency.", self._create)
        self._show_archived = QCheckBox("Show archived")
        self._show_archived.setObjectName("showArchived")
        self._edit = styled_button("Edit", "editAccount")
        self._archive = styled_button("Archive", "archiveAccount", kind="danger")
        self._restore = styled_button("Restore", "restoreAccount")

        toolbar = QHBoxLayout()
        toolbar.addWidget(self._show_archived)
        toolbar.addStretch(1)
        toolbar.addWidget(self._edit)
        toolbar.addWidget(self._archive)
        toolbar.addWidget(self._restore)

        self._table = QTableWidget(0, 5)
        self._table.setObjectName("tableAccounts")
        self._table.setHorizontalHeaderLabels(["Name", "Type", "Currency", "Balance", "Status"])
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table.verticalHeader().setVisible(False)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self._table.setAlternatingRowColors(True)

        self._empty_create = styled_button("Create account", "emptyCreateAccount", kind="primary")
        self._empty = empty_state(
            "No accounts yet",
            "Add the places you keep money. Opening balances become the starting ledger.",
            self._empty_create,
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)
        layout.addWidget(header)
        layout.addLayout(toolbar)
        layout.addWidget(self._table, 1)
        layout.addWidget(self._empty, 1)

        self._create.clicked.connect(self.create_account)
        self._empty_create.clicked.connect(self.create_account)
        self._edit.clicked.connect(self.edit_selected)
        self._archive.clicked.connect(self.archive_selected)
        self._restore.clicked.connect(self.restore_selected)
        self._show_archived.toggled.connect(self.refresh)
        self._table.itemSelectionChanged.connect(self._sync_actions)
        self._rows: list[Account] = []

    def set_changed_handler(self, handler: Callable[[], None]) -> None:
        self._changed = handler

    def refresh(self) -> None:
        include_archived = self._show_archived.isChecked()
        balances = {
            str(account.id): balance
            for account, balance in self._context.transactions.list_balances(
                include_archived=include_archived
            )
        }
        self._rows = self._context.accounts.list(include_archived=include_archived)
        self._table.setRowCount(len(self._rows))
        for row, account in enumerate(self._rows):
            self._table.setItem(row, 0, QTableWidgetItem(account.name))
            self._table.setItem(row, 1, QTableWidgetItem(account_type_label(account.account_type)))
            self._table.setItem(row, 2, QTableWidgetItem(account.currency.code))
            balance = balances.get(str(account.id))
            amount = format_money(balance) if balance is not None else "—"
            item = QTableWidgetItem(amount)
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._table.setItem(row, 3, item)
            status = "Archived" if account.archived else "Active"
            self._table.setItem(row, 4, QTableWidgetItem(status))
        has_rows = bool(self._rows)
        self._table.setVisible(has_rows)
        self._empty.setVisible(not has_rows)
        self._sync_actions()

    def create_account(self) -> None:
        dialog = AccountDialog(self, default_currency=self._context.settings.default_currency())
        if dialog.exec() != AccountDialog.DialogCode.Accepted:
            return
        try:
            self._context.accounts.create(dialog.create_command())
        except Exception as exc:
            show_error(self, exc)
            return
        self._notify()

    def edit_selected(self) -> None:
        account = self._selected()
        if account is None:
            return
        dialog = AccountDialog(
            self,
            default_currency=account.currency.code,
            account=account,
        )
        if dialog.exec() != AccountDialog.DialogCode.Accepted:
            return
        try:
            self._context.accounts.update(dialog.update_command())
        except Exception as exc:
            show_error(self, exc)
            return
        self._notify()

    def archive_selected(self) -> None:
        account = self._selected()
        if account is None or account.archived:
            return
        message = f"Archive {account.name}? History stays available."
        if not confirm(self, "Archive account", message):
            return
        try:
            self._context.accounts.archive(str(account.id))
        except Exception as exc:
            show_error(self, exc)
            return
        self._notify()

    def restore_selected(self) -> None:
        account = self._selected()
        if account is None or not account.archived:
            return
        try:
            self._context.accounts.restore(str(account.id))
        except Exception as exc:
            show_error(self, exc)
            return
        self._notify()

    def _selected(self) -> Account | None:
        row = self._table.currentRow()
        if row < 0 or row >= len(self._rows):
            return None
        return self._rows[row]

    def _sync_actions(self) -> None:
        account = self._selected()
        self._edit.setEnabled(account is not None and not account.archived)
        self._archive.setEnabled(account is not None and not account.archived)
        self._restore.setEnabled(account is not None and account.archived)

    def _notify(self) -> None:
        self.refresh()
        if self._changed is not None:
            self._changed()
