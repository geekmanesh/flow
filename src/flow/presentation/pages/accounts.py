"""Account management page."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from flow.domain.accounts import Account
from flow.domain.money import Money
from flow.presentation.components.feedback import confirm, show_error
from flow.presentation.components.glyphs import account_icon
from flow.presentation.components.widgets import (
    apply_page_layout,
    create_button,
    data_table,
    empty_state,
    page_header,
    restore_selection,
    search_field,
    selected_row,
    styled_button,
    table_cell,
)
from flow.presentation.context import AppContext
from flow.presentation.dialogs.account_dialog import AccountDialog
from flow.presentation.dialogs.details import AccountDetailsDialog
from flow.presentation.formatters import account_type_label, format_money


class AccountsPage(QWidget):
    """Create, edit, archive, and restore accounts."""

    def __init__(self, context: AppContext, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._context = context
        self.setObjectName("pageAccounts")
        self._changed: Callable[[str], None] | None = None

        self._create = create_button("New account", "newAccount")
        header = page_header(
            "Accounts", "The places you keep money. Each one holds a single currency.", self._create
        )
        self._search = search_field("accountSearch", "Search accounts")
        self._show_archived = QCheckBox("Show archived")
        self._show_archived.setObjectName("showArchived")
        self._details = styled_button("Details", "accountDetails")
        self._edit = styled_button("Edit", "editAccount")
        self._archive = styled_button("Archive", "archiveAccount", kind="danger")
        self._restore = styled_button("Restore", "restoreAccount")

        self._toolbar = QWidget()
        toolbar = QHBoxLayout(self._toolbar)
        toolbar.setContentsMargins(0, 0, 0, 0)
        toolbar.setSpacing(10)
        toolbar.addWidget(self._search, 1)
        toolbar.addWidget(self._show_archived)
        toolbar.addWidget(self._details)
        toolbar.addWidget(self._edit)
        toolbar.addWidget(self._archive)
        toolbar.addWidget(self._restore)

        self._table = data_table(
            "tableAccounts",
            ["Name", "Type", "Currency", "Balance", "Status"],
        )

        self._empty_create = create_button("Create account", "emptyCreateAccount")
        self._empty = empty_state(
            "No accounts yet",
            "Add the places you keep money. Opening balances become the starting ledger.",
            self._empty_create,
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)
        apply_page_layout(self)
        layout.addWidget(header)
        layout.addWidget(self._toolbar)
        layout.addWidget(self._table, 1)
        layout.addWidget(self._empty, 1)

        self._create.clicked.connect(self.create_account)
        self._empty_create.clicked.connect(self.create_account)
        self._details.clicked.connect(self.show_selected)
        self._edit.clicked.connect(self.edit_selected)
        self._archive.clicked.connect(self.archive_selected)
        self._restore.clicked.connect(self.restore_selected)
        self._show_archived.toggled.connect(self.refresh)
        self._search.textChanged.connect(self.refresh)
        self._table.itemSelectionChanged.connect(self._sync_actions)
        self._table.cellDoubleClicked.connect(self._open_row)
        self._rows: list[Account] = []
        self._balances: dict[str, Money] = {}

    def apply_scale(self) -> None:
        apply_page_layout(self)

    def set_changed_handler(self, handler: Callable[[str], None]) -> None:
        self._changed = handler

    def search_text(self) -> str:
        return self._search.text()

    def set_search(self, query: str) -> None:
        self._search.setText(query)

    def refresh(self) -> None:
        selected = self._selected()
        selected_id = selected.id if selected is not None else None
        include_archived = self._show_archived.isChecked()
        self._balances = {
            str(account.id): balance
            for account, balance in self._context.transactions.list_balances(
                include_archived=include_archived
            )
        }
        accounts = self._context.accounts.list(include_archived=include_archived)
        query = self._search.text().strip().lower()
        if query:
            accounts = [
                account
                for account in accounts
                if query in account.name.lower() or query in account.account_type.value
            ]
        self._rows = accounts
        self._table.setRowCount(len(self._rows))
        tokens = self._context.theme_tokens()
        for row, account in enumerate(self._rows):
            balance = self._balances.get(str(account.id))
            cells = (
                table_cell(account.name, glyph=account_icon(account.account_type, tokens)),
                table_cell(account_type_label(account.account_type), color=tokens.text_muted),
                table_cell(account.currency.code, color=tokens.text_muted),
                table_cell(format_money(balance) if balance is not None else "—", numeric=True),
                table_cell(
                    "Archived" if account.archived else "Active",
                    color=tokens.text_muted,
                ),
            )
            for column, cell in enumerate(cells):
                self._table.setItem(row, column, cell)
        restore_selection(
            self._table,
            next((row for row, item in enumerate(self._rows) if item.id == selected_id), None),
        )
        header = self._table.horizontalHeaderItem(3)
        if header is not None:
            header.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        known = self._context.accounts.list(include_archived=True)
        has_accounts = bool(known)
        all_archived = has_accounts and all(account.archived for account in known)
        has_rows = bool(self._rows)
        self._toolbar.setVisible(has_accounts)
        self._table.setVisible(has_rows)
        self._empty.setVisible(not has_rows)
        self._empty_create.setVisible(not has_accounts)
        self._set_empty_copy(
            has_accounts=has_accounts,
            only_hidden=all_archived and not include_archived,
        )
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
        self._notify("Account created")

    def show_selected(self) -> None:
        account = self._selected()
        if account is None:
            return
        dialog = AccountDetailsDialog(
            self,
            account=account,
            balance=self._balances.get(str(account.id)),
        )
        dialog.exec()
        if dialog.edit_requested:
            self.edit_selected()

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
        self._notify("Account updated")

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
        self._notify("Account archived")

    def restore_selected(self) -> None:
        account = self._selected()
        if account is None or not account.archived:
            return
        try:
            self._context.accounts.restore(str(account.id))
        except Exception as exc:
            show_error(self, exc)
            return
        self._notify("Account restored")

    def _selected(self) -> Account | None:
        row = selected_row(self._table)
        if row is None or row >= len(self._rows):
            return None
        return self._rows[row]

    def _open_row(self, _row: int, _column: int) -> None:
        self.show_selected()

    def _sync_actions(self) -> None:
        account = self._selected()
        self._details.setEnabled(account is not None)
        self._edit.setEnabled(account is not None and not account.archived)
        self._archive.setEnabled(account is not None and not account.archived)
        self._restore.setEnabled(account is not None and account.archived)

    def _set_empty_copy(self, *, has_accounts: bool, only_hidden: bool) -> None:
        heading = self._empty.findChild(QLabel, "emptyTitle")
        detail = None
        for child in self._empty.findChildren(QLabel):
            if child.objectName() == "muted":
                detail = child
                break
        if heading is None:
            return
        if only_hidden:
            heading.setText("All accounts are archived")
            if detail is not None:
                detail.setText("Turn on Show archived to view or restore them.")
            return
        if has_accounts:
            heading.setText("No matching accounts")
            if detail is not None:
                detail.setText("Try a different name or turn on archived accounts.")
            return
        heading.setText("No accounts yet")
        if detail is not None:
            detail.setText(
                "Add the places you keep money. Opening balances become the starting ledger."
            )

    def _notify(self, message: str) -> None:
        self.refresh()
        if self._changed is not None:
            self._changed(message)
