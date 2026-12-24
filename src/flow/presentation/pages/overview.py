"""Overview page with live balances and recent activity."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from flow.domain.accounts import Account
from flow.domain.money import Money
from flow.domain.transactions import LedgerTransaction
from flow.presentation.components.widgets import (
    empty_state,
    metric_card,
    page_header,
    styled_button,
)
from flow.presentation.context import AppContext
from flow.presentation.formatters import account_type_label, format_money, transaction_type_label


class OverviewPage(QWidget):
    """Show totals, accounts, and recent ledger activity."""

    def __init__(self, context: AppContext, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._context = context
        self.setObjectName("pageOverview")
        self._account_handler: Callable[[], None] | None = None
        self._transaction_handler: Callable[[], None] | None = None

        self._new_account = styled_button("New account", "overviewNewAccount", kind="primary")
        self._new_transaction = styled_button("New transaction", "overviewNewTransaction")
        header = page_header("Overview", "Balances come from the posted ledger.", self._new_account)

        actions = QHBoxLayout()
        actions.addStretch(1)
        actions.addWidget(self._new_transaction)

        self._metrics = QGridLayout()
        self._metrics.setSpacing(12)
        self._accounts = _table("overviewAccounts", ["Account", "Type", "Balance"])
        self._recent = _table("overviewRecent", ["Date", "Type", "Description", "Amount"])

        self._empty_create = styled_button(
            "Create first account",
            "overviewEmptyCreate",
            kind="primary",
        )
        self._empty = empty_state(
            "Start with an account",
            "Create a cash, bank, or wallet account, then record income, expenses, and transfers.",
            self._empty_create,
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)
        layout.addWidget(header)
        layout.addLayout(actions)
        layout.addLayout(self._metrics)
        self._accounts_label = QLabel("Accounts")
        layout.addWidget(self._accounts_label)
        layout.addWidget(self._accounts, 1)
        self._recent_label = QLabel("Recent activity")
        layout.addWidget(self._recent_label)
        layout.addWidget(self._recent, 1)
        layout.addWidget(self._empty, 1)

        self._new_account.clicked.connect(self._request_account)
        self._empty_create.clicked.connect(self._request_account)
        self._new_transaction.clicked.connect(self._request_transaction)

    def bind_actions(
        self,
        *,
        create_account: Callable[[], None],
        create_transaction: Callable[[], None],
    ) -> None:
        self._account_handler = create_account
        self._transaction_handler = create_transaction

    def refresh(self) -> None:
        balances = self._context.transactions.list_balances()
        history = list(reversed(self._context.transactions.history()))
        has_accounts = bool(balances)
        self._empty.setVisible(not has_accounts)
        self._accounts.setVisible(has_accounts)
        self._recent.setVisible(has_accounts)
        self._accounts_label.setVisible(has_accounts)
        self._recent_label.setVisible(has_accounts)
        self._new_transaction.setEnabled(has_accounts)
        self._fill_metrics(balances)
        self._fill_accounts(balances)
        self._fill_recent(history[:8])

    def _fill_metrics(self, balances: list[tuple[Account, Money]]) -> None:
        while self._metrics.count():
            item = self._metrics.takeAt(0)
            if item is None:
                continue
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.setParent(None)
                widget.deleteLater()
        totals: dict[str, Money] = {}
        for _account, balance in balances:
            current = totals.get(balance.currency.code)
            totals[balance.currency.code] = balance if current is None else current + balance
        if not totals:
            self._metrics.addWidget(metric_card("Total balance", "—", "overviewTotal"), 0, 0)
            return
        for index, (code, total) in enumerate(sorted(totals.items())):
            card = metric_card(f"Total {code}", format_money(total), f"overviewTotal{code}")
            self._metrics.addWidget(card, 0, index)

    def _fill_accounts(self, balances: list[tuple[Account, Money]]) -> None:
        self._accounts.setRowCount(len(balances))
        for row, (account, balance) in enumerate(balances):
            self._accounts.setItem(row, 0, QTableWidgetItem(account.name))
            type_label = account_type_label(account.account_type)
            self._accounts.setItem(row, 1, QTableWidgetItem(type_label))
            item = QTableWidgetItem(format_money(balance))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._accounts.setItem(row, 2, item)

    def _fill_recent(self, history: list[LedgerTransaction]) -> None:
        self._recent.setRowCount(len(history))
        for row, transaction in enumerate(history):
            self._recent.setItem(row, 0, QTableWidgetItem(transaction.occurred_on.isoformat()))
            self._recent.setItem(
                row,
                1,
                QTableWidgetItem(transaction_type_label(transaction.transaction_type)),
            )
            self._recent.setItem(row, 2, QTableWidgetItem(transaction.description or "—"))
            self._recent.setItem(row, 3, QTableWidgetItem(format_money(transaction.amount)))

    def _request_account(self) -> None:
        if self._account_handler is not None:
            self._account_handler()

    def _request_transaction(self) -> None:
        if self._transaction_handler is not None:
            self._transaction_handler()


def _table(object_name: str, headers: list[str]) -> QTableWidget:
    table = QTableWidget(0, len(headers))
    table.setObjectName(object_name)
    table.setHorizontalHeaderLabels(headers)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    table.verticalHeader().setVisible(False)
    table.setMinimumHeight(180)
    table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    table.setAlternatingRowColors(True)
    return table
