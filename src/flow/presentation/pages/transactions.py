"""Transaction history and posting page."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from flow.core.errors import ValidationError
from flow.domain.accounts import Account
from flow.domain.transactions import LedgerTransaction, TransactionStatus, TransactionType
from flow.presentation.components.feedback import confirm, show_error
from flow.presentation.components.glyphs import transaction_icon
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
from flow.presentation.dialogs.details import TransactionDetailsDialog
from flow.presentation.dialogs.transaction_dialog import TransactionDialog
from flow.presentation.formatters import (
    amount_color,
    format_date,
    format_money,
    status_label,
    transaction_type_label,
)


class TransactionsPage(QWidget):
    """Post, filter, edit, and void ledger transactions."""

    def __init__(self, context: AppContext, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._context = context
        self.setObjectName("pageTransactions")
        self._changed: Callable[[str], None] | None = None
        self._open_accounts: Callable[[], None] | None = None
        self._rows: list[LedgerTransaction] = []
        self._accounts: dict[str, Account] = {}

        self._create = create_button("New transaction", "newTransaction")
        header = page_header(
            "Transactions",
            "Money in, money out, and transfers. Voided entries stay listed.",
            self._create,
        )

        self._search = search_field("transactionSearch", "Search description or account")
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
        self._all_dates = QCheckBox("All dates")
        self._all_dates.setObjectName("transactionAllDates")
        self._all_dates.setChecked(True)
        self._start = QDateEdit()
        self._start.setObjectName("transactionStart")
        self._start.setCalendarPopup(True)
        self._start.setDisplayFormat("dd MMM yyyy")
        self._start.setDate(QDate.currentDate().addMonths(-1))
        self._end = QDateEdit()
        self._end.setObjectName("transactionEnd")
        self._end.setCalendarPopup(True)
        self._end.setDisplayFormat("dd MMM yyyy")
        self._end.setDate(QDate.currentDate())

        self._details = styled_button("Details", "transactionDetails")
        self._edit = styled_button("Edit", "editTransaction")
        self._void = styled_button("Void", "voidTransaction", kind="danger")

        self._filters = QWidget()
        filters = QVBoxLayout(self._filters)
        filters.setContentsMargins(0, 0, 0, 0)
        filters.setSpacing(10)
        top = QHBoxLayout()
        top.addWidget(self._search, 1)
        top.addWidget(self._type_filter)
        top.addWidget(self._account_filter)
        dates = QHBoxLayout()
        dates.addWidget(self._all_dates)
        dates.addWidget(self._start)
        dates.addWidget(self._end)
        dates.addStretch(1)
        dates.addWidget(self._details)
        dates.addWidget(self._edit)
        dates.addWidget(self._void)
        filters.addLayout(top)
        filters.addLayout(dates)

        self._table = data_table(
            "tableTransactions",
            ["Date", "Type", "Account", "Description", "Amount", "Status"],
            stretch=(2, 3),
        )

        self._empty_create = create_button(
            "Record transaction",
            "emptyCreateTransaction",
        )
        self._empty = empty_state(
            "No transactions yet",
            "Record income, expenses, deposits, withdrawals, or transfers between accounts.",
            self._empty_create,
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)
        apply_page_layout(self)
        layout.addWidget(header)
        layout.addWidget(self._filters)
        layout.addWidget(self._table, 1)
        layout.addWidget(self._empty, 1)

        self._create.clicked.connect(self.create_transaction)
        self._empty_create.clicked.connect(self._empty_action)
        self._details.clicked.connect(self.show_selected)
        self._edit.clicked.connect(self.edit_selected)
        self._void.clicked.connect(self.void_selected)
        self._search.textChanged.connect(self.refresh)
        self._type_filter.currentIndexChanged.connect(self.refresh)
        self._account_filter.currentIndexChanged.connect(self.refresh)
        self._all_dates.toggled.connect(self._sync_date_filters)
        self._start.dateChanged.connect(self.refresh)
        self._end.dateChanged.connect(self.refresh)
        self._table.itemSelectionChanged.connect(self._sync_actions)
        self._table.cellDoubleClicked.connect(self._open_row)
        self._sync_date_filters()

    def apply_scale(self) -> None:
        apply_page_layout(self)

    def set_changed_handler(self, handler: Callable[[str], None]) -> None:
        self._changed = handler

    def set_open_accounts_handler(self, handler: Callable[[], None]) -> None:
        self._open_accounts = handler

    def search_text(self) -> str:
        return self._search.text()

    def set_search(self, query: str) -> None:
        self._search.setText(query)

    def refresh(self) -> None:
        selected = self._selected()
        selected_id = selected.id if selected is not None else None
        accounts = self._context.accounts.list(include_archived=True)
        self._accounts = {str(account.id): account for account in accounts}
        self._reload_account_filter(accounts)

        transaction_type = self._type_filter.currentData()
        account_id = self._account_filter.currentData()
        start, end = self._date_range()
        history = self._context.transactions.history(
            account_id=account_id if isinstance(account_id, str) else None,
            transaction_type=(
                transaction_type if isinstance(transaction_type, TransactionType) else None
            ),
            start=start,
            end=end,
        )
        query = self._search.text().strip().lower()
        if query:
            history = [item for item in history if self._matches(item, query)]
        self._rows = list(reversed(history))
        tokens = self._context.theme_tokens()
        self._table.setRowCount(len(self._rows))
        for row, transaction in enumerate(self._rows):
            voided = transaction.status is TransactionStatus.VOIDED
            cells = (
                table_cell(format_date(transaction.occurred_on), color=tokens.text_muted),
                table_cell(
                    transaction_type_label(transaction.transaction_type),
                    glyph=transaction_icon(transaction, tokens),
                ),
                table_cell(self._account_label(transaction)),
                table_cell(transaction.description or "—"),
                table_cell(
                    format_money(transaction.amount),
                    color=amount_color(transaction, tokens).name(),
                    numeric=True,
                    struck=voided,
                ),
                table_cell(status_label(transaction.status), color=tokens.text_muted),
            )
            for column, cell in enumerate(cells):
                self._table.setItem(row, column, cell)
        restore_selection(
            self._table,
            next((row for row, item in enumerate(self._rows) if item.id == selected_id), None),
        )
        header = self._table.horizontalHeaderItem(4)
        if header is not None:
            header.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        has_accounts = bool(self._context.accounts.list())
        has_history = bool(self._context.transactions.history())
        has_rows = bool(self._rows)
        self._create.setEnabled(has_accounts)
        self._empty_create.setEnabled(has_accounts)
        self._filters.setVisible(bool(accounts))
        self._table.setVisible(has_rows)
        self._empty.setVisible(not has_rows)
        self._set_empty_copy(has_history=has_history, has_accounts=has_accounts)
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
        self._notify("Transaction recorded")

    def show_selected(self) -> None:
        transaction = self._selected()
        if transaction is None:
            return
        dialog = TransactionDetailsDialog(
            self,
            transaction=transaction,
            account_label=self._account_label(transaction),
        )
        dialog.exec()
        if dialog.edit_requested:
            self.edit_selected()
        elif dialog.void_requested:
            self.void_selected()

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
        self._notify("Transaction updated")

    def void_selected(self) -> None:
        transaction = self._selected()
        if transaction is None or transaction.status is TransactionStatus.VOIDED:
            return
        if not confirm(
            self,
            "Void transaction",
            f"Void {_describe(transaction)}? It stays in history and no longer affects balances.",
        ):
            return
        try:
            self._context.transactions.void(str(transaction.id))
        except Exception as exc:
            show_error(self, exc)
            return
        self._notify("Transaction voided")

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

    def _matches(self, transaction: LedgerTransaction, query: str) -> bool:
        if query in transaction.description.lower() or query in transaction.notes.lower():
            return True
        return query in self._account_label(transaction).lower()

    def _selected(self) -> LedgerTransaction | None:
        row = selected_row(self._table)
        if row is None or row >= len(self._rows):
            return None
        return self._rows[row]

    def _open_row(self, _row: int, _column: int) -> None:
        self.show_selected()

    def _sync_actions(self) -> None:
        transaction = self._selected()
        posted = transaction is not None and transaction.status is TransactionStatus.POSTED
        self._details.setEnabled(transaction is not None)
        self._edit.setEnabled(posted)
        self._void.setEnabled(posted)

    def _sync_date_filters(self) -> None:
        enabled = not self._all_dates.isChecked()
        self._start.setVisible(enabled)
        self._end.setVisible(enabled)
        self._start.setEnabled(enabled)
        self._end.setEnabled(enabled)
        self.refresh()

    def _date_range(self) -> tuple[date | None, date | None]:
        if self._all_dates.isChecked():
            return None, None
        start = self._qdate(self._start.date())
        end = self._qdate(self._end.date())
        if start > end:
            return end, start
        return start, end

    def _qdate(self, value: QDate) -> date:
        return date(value.year(), value.month(), value.day())

    def _empty_action(self) -> None:
        if not self._context.accounts.list() and self._open_accounts is not None:
            self._open_accounts()
            return
        self.create_transaction()

    def _set_empty_copy(self, *, has_history: bool, has_accounts: bool) -> None:
        heading = self._empty.findChild(QLabel, "emptyTitle")
        detail = None
        for child in self._empty.findChildren(QLabel):
            if child.objectName() == "muted":
                detail = child
                break
        if heading is None:
            return
        if not has_accounts:
            heading.setText("Create an account first")
            if detail is not None:
                detail.setText("Transactions need an account before they can be recorded.")
            self._empty_create.setText("Go to accounts")
            self._empty_create.setEnabled(True)
            self._empty_create.setVisible(True)
            return
        if has_history:
            heading.setText("No matching transactions")
            if detail is not None:
                detail.setText("Try a different search, type, account, or date range.")
            self._empty_create.setVisible(False)
            return
        heading.setText("No transactions yet")
        if detail is not None:
            detail.setText(
                "Record income, expenses, deposits, withdrawals, or transfers between accounts."
            )
        self._empty_create.setText("Record transaction")
        self._empty_create.setVisible(True)

    def _notify(self, message: str) -> None:
        self.refresh()
        if self._changed is not None:
            self._changed(message)


def _describe(transaction: LedgerTransaction) -> str:
    summary = (
        f"{transaction_type_label(transaction.transaction_type).lower()} of "
        f"{format_money(transaction.amount)} on {format_date(transaction.occurred_on)}"
    )
    if transaction.description:
        return f"{summary} ({transaction.description})"
    return summary
