"""Transaction history and posting page."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from flow.core.errors import ValidationError
from flow.domain.accounts import Account
from flow.domain.transactions import LedgerTransaction, TransactionStatus, TransactionType
from flow.presentation.components.feedback import confirm, show_error
from flow.presentation.components.widgets import empty_state, page_header, styled_button
from flow.presentation.context import AppContext
from flow.presentation.dialogs.transaction_dialog import TransactionDialog
from flow.presentation.formatters import format_money, status_label, transaction_type_label


class TransactionsPage(QWidget):
    """Post, filter, edit, and void ledger transactions."""

    def __init__(self, context: AppContext, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._context = context
        self.setObjectName("pageTransactions")
        self._changed: Callable[[], None] | None = None
        self._rows: list[LedgerTransaction] = []
        self._accounts: dict[str, Account] = {}

        self._create = styled_button("New transaction", "newTransaction", kind="primary")
        header = page_header(
            "Transactions",
            "Posted activity updates balances. Voided rows stay in history.",
            self._create,
        )

        self._search = QLineEdit()
        self._search.setObjectName("transactionSearch")
        self._search.setPlaceholderText("Search description")
        self._type_filter = QComboBox()
        self._type_filter.setObjectName("transactionTypeFilter")
        self._type_filter.addItem("All types", None)
        for transaction_type in (
            TransactionType.INCOME,
            TransactionType.EXPENSE,
            TransactionType.TRANSFER,
            TransactionType.DEPOSIT,
            TransactionType.WITHDRAWAL,
        ):
            self._type_filter.addItem(transaction_type_label(transaction_type), transaction_type)
        self._account_filter = QComboBox()
        self._account_filter.setObjectName("transactionAccountFilter")

        self._edit = styled_button("Edit", "editTransaction")
        self._void = styled_button("Void", "voidTransaction", kind="danger")

        filters = QHBoxLayout()
        filters.addWidget(self._search, 1)
        filters.addWidget(self._type_filter)
        filters.addWidget(self._account_filter)
        filters.addWidget(self._edit)
        filters.addWidget(self._void)

        self._table = QTableWidget(0, 6)
        self._table.setObjectName("tableTransactions")
        self._table.setHorizontalHeaderLabels(
            ["Date", "Type", "Account", "Description", "Amount", "Status"]
        )
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table.verticalHeader().setVisible(False)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self._table.setAlternatingRowColors(True)

        self._empty_create = styled_button(
            "Record transaction",
            "emptyCreateTransaction",
            kind="primary",
        )
        self._empty = empty_state(
            "No transactions yet",
            "Record income, expenses, deposits, withdrawals, or transfers between accounts.",
            self._empty_create,
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)
        layout.addWidget(header)
        layout.addLayout(filters)
        layout.addWidget(self._table, 1)
        layout.addWidget(self._empty, 1)

        self._create.clicked.connect(self.create_transaction)
        self._empty_create.clicked.connect(self.create_transaction)
        self._edit.clicked.connect(self.edit_selected)
        self._void.clicked.connect(self.void_selected)
        self._search.textChanged.connect(self.refresh)
        self._type_filter.currentIndexChanged.connect(self.refresh)
        self._account_filter.currentIndexChanged.connect(self.refresh)
        self._table.itemSelectionChanged.connect(self._sync_actions)

    def set_changed_handler(self, handler: Callable[[], None]) -> None:
        self._changed = handler

    def refresh(self) -> None:
        accounts = self._context.accounts.list(include_archived=True)
        self._accounts = {str(account.id): account for account in accounts}
        self._reload_account_filter(accounts)

        transaction_type = self._type_filter.currentData()
        account_id = self._account_filter.currentData()
        history = self._context.transactions.history(
            account_id=account_id if isinstance(account_id, str) else None,
            transaction_type=(
                transaction_type if isinstance(transaction_type, TransactionType) else None
            ),
        )
        query = self._search.text().strip().lower()
        if query:
            history = [item for item in history if query in item.description.lower()]
        self._rows = list(reversed(history))
        self._table.setRowCount(len(self._rows))
        for row, transaction in enumerate(self._rows):
            self._table.setItem(row, 0, QTableWidgetItem(transaction.occurred_on.isoformat()))
            self._table.setItem(
                row,
                1,
                QTableWidgetItem(transaction_type_label(transaction.transaction_type)),
            )
            self._table.setItem(row, 2, QTableWidgetItem(self._account_label(transaction)))
            self._table.setItem(row, 3, QTableWidgetItem(transaction.description or "—"))
            amount = QTableWidgetItem(format_money(transaction.amount))
            amount.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._table.setItem(row, 4, amount)
            self._table.setItem(row, 5, QTableWidgetItem(status_label(transaction.status)))

        has_accounts = bool(self._context.accounts.list())
        has_rows = bool(self._rows)
        self._create.setEnabled(has_accounts)
        self._empty_create.setEnabled(has_accounts)
        self._table.setVisible(has_rows)
        self._empty.setVisible(not has_rows)
        self._sync_actions()

    def create_transaction(self) -> None:
        accounts = self._context.accounts.list()
        if not accounts:
            show_error(self, ValidationError("Create an account before recording a transaction."))
            return
        dialog = TransactionDialog(self, accounts=accounts)
        if dialog.exec() != TransactionDialog.DialogCode.Accepted:
            return
        try:
            self._post(dialog)
        except Exception as exc:
            show_error(self, exc)
            return
        self._notify()

    def edit_selected(self) -> None:
        transaction = self._selected()
        if transaction is None or transaction.status is TransactionStatus.VOIDED:
            return
        dialog = TransactionDialog(
            self,
            accounts=self._context.accounts.list(include_archived=True),
            transaction=transaction,
        )
        if dialog.exec() != TransactionDialog.DialogCode.Accepted:
            return
        try:
            self._context.transactions.edit(dialog.edit_command())
        except Exception as exc:
            show_error(self, exc)
            return
        self._notify()

    def void_selected(self) -> None:
        transaction = self._selected()
        if transaction is None or transaction.status is TransactionStatus.VOIDED:
            return
        if not confirm(
            self,
            "Void transaction",
            "Void this transaction? It stays in history and no longer affects balances.",
        ):
            return
        try:
            self._context.transactions.void(str(transaction.id))
        except Exception as exc:
            show_error(self, exc)
            return
        self._notify()

    def _post(self, dialog: TransactionDialog) -> None:
        transaction_type = dialog.selected_type()
        if transaction_type is TransactionType.INCOME:
            self._context.transactions.record_income(dialog.income_command())
        elif transaction_type is TransactionType.EXPENSE:
            self._context.transactions.record_expense(dialog.expense_command())
        elif transaction_type is TransactionType.DEPOSIT:
            self._context.transactions.deposit(dialog.deposit_command())
        elif transaction_type is TransactionType.WITHDRAWAL:
            self._context.transactions.withdraw(dialog.withdraw_command())
        else:
            self._context.transactions.transfer(dialog.transfer_command())

    def _reload_account_filter(self, accounts: list[Account]) -> None:
        current = self._account_filter.currentData()
        self._account_filter.blockSignals(True)
        self._account_filter.clear()
        self._account_filter.addItem("All accounts", None)
        for account in accounts:
            self._account_filter.addItem(account.name, str(account.id))
        index = self._account_filter.findData(current)
        self._account_filter.setCurrentIndex(index if index >= 0 else 0)
        self._account_filter.blockSignals(False)

    def _account_label(self, transaction: LedgerTransaction) -> str:
        source = self._accounts.get(str(transaction.source_account_id or ""))
        destination = self._accounts.get(str(transaction.destination_account_id or ""))
        if source is not None and destination is not None:
            return f"{source.name} → {destination.name}"
        account = source or destination
        return account.name if account is not None else "—"

    def _selected(self) -> LedgerTransaction | None:
        row = self._table.currentRow()
        if row < 0 or row >= len(self._rows):
            return None
        return self._rows[row]

    def _sync_actions(self) -> None:
        transaction = self._selected()
        posted = transaction is not None and transaction.status is TransactionStatus.POSTED
        self._edit.setEnabled(posted)
        self._void.setEnabled(posted)

    def _notify(self) -> None:
        self.refresh()
        if self._changed is not None:
            self._changed()
