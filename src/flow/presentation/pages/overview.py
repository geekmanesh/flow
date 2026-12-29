"""Overview page with live balances and recent activity."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from flow.domain.accounts import Account
from flow.domain.money import Money
from flow.domain.transactions import LedgerTransaction, TransactionStatus
from flow.presentation.components.glyphs import account_icon, transaction_icon
from flow.presentation.components.widgets import (
    apply_page_layout,
    create_button,
    data_table,
    empty_state,
    metric_card,
    page_header,
    section_title,
    table_cell,
)
from flow.presentation.context import AppContext
from flow.presentation.design.scale import scaled
from flow.presentation.formatters import (
    account_type_label,
    amount_color,
    format_date,
    format_money,
    transaction_type_label,
)


class OverviewPage(QWidget):
    """Show totals, accounts, and recent ledger activity."""

    def __init__(self, context: AppContext, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._context = context
        self.setObjectName("pageOverview")
        self._account_handler: Callable[[], None] | None = None
        self._transaction_handler: Callable[[], None] | None = None
        self._open_accounts: Callable[[], None] | None = None
        self._open_transactions: Callable[[], None] | None = None

        self._new_account = create_button("New account", "overviewNewAccount", kind="secondary")
        self._new_transaction = create_button("New transaction", "overviewNewTransaction")
        header = page_header(
            "Overview",
            "What you hold, kept separate for each currency.",
            self._new_account,
            self._new_transaction,
        )

        self._metrics_host = QWidget()
        self._metrics = QGridLayout(self._metrics_host)
        self._metrics.setContentsMargins(0, 0, 0, 0)
        self._metrics.setSpacing(scaled(12))
        self._metric_cards: list[QFrame] = []
        self._accounts = data_table("overviewAccounts", ["Account", "Type", "Balance"])
        self._recent = data_table(
            "overviewRecent", ["Date", "Type", "Description", "Amount"], stretch=(2,)
        )

        self._empty_create = create_button(
            "Create first account",
            "overviewEmptyCreate",
        )
        self._empty = empty_state(
            "Start with an account",
            "Create a cash, bank, or wallet account, then record income, expenses, and transfers.",
            self._empty_create,
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(scaled(28), scaled(24), scaled(28), scaled(24))
        layout.setSpacing(scaled(16))
        layout.addWidget(header)
        layout.addWidget(self._metrics_host)
        self._accounts_label = section_title("Accounts")
        self._accounts_label.setContentsMargins(0, scaled(12), 0, 0)
        layout.addWidget(self._accounts_label)
        layout.addWidget(self._accounts)
        self._recent_label = section_title("Recent activity")
        self._recent_label.setContentsMargins(0, scaled(12), 0, 0)
        layout.addWidget(self._recent_label)
        layout.addWidget(self._recent)
        layout.addWidget(self._empty, 1)
        layout.addStretch(1)

        self._new_account.clicked.connect(self._request_account)
        self._empty_create.clicked.connect(self._request_account)
        self._new_transaction.clicked.connect(self._request_transaction)
        self._accounts.cellDoubleClicked.connect(self._open_account_row)
        self._recent.cellDoubleClicked.connect(self._open_recent_row)

    def apply_scale(self) -> None:
        apply_page_layout(self)
        self._metrics.setSpacing(scaled(12))
        self.relayout_metrics()

    def relayout_metrics(self) -> None:
        if not self._metric_cards:
            return
        available = max(self._metrics_host.width(), scaled(220))
        columns = max(1, available // scaled(220))
        for card in self._metric_cards:
            self._metrics.removeWidget(card)
        # The lead card shares its row only when every other total fits beside it.
        others = len(self._metric_cards) - 1
        lead_span = columns - others
        if lead_span < 2:
            columns = min(columns, others)
            lead_span = columns
        self._metrics.addWidget(self._metric_cards[0], 0, 0, 1, lead_span)
        for index, card in enumerate(self._metric_cards[1:], start=lead_span):
            self._metrics.addWidget(card, index // columns, index % columns)
        for column in range(max(columns, self._metrics.columnCount())):
            self._metrics.setColumnStretch(column, 1 if column < columns else 0)

    def bind_actions(
        self,
        *,
        create_account: Callable[[], None],
        create_transaction: Callable[[], None],
        open_accounts: Callable[[], None] | None = None,
        open_transactions: Callable[[], None] | None = None,
    ) -> None:
        self._account_handler = create_account
        self._transaction_handler = create_transaction
        self._open_accounts = open_accounts
        self._open_transactions = open_transactions

    def refresh(self) -> None:
        balances = self._context.transactions.list_balances()
        history = list(reversed(self._context.transactions.history()))
        has_accounts = bool(balances)
        if not has_accounts:
            self._metric_cards = []
        self._empty.setVisible(not has_accounts)
        self._metrics_host.setVisible(has_accounts)
        self._accounts.setVisible(has_accounts)
        self._recent.setVisible(has_accounts)
        self._accounts_label.setVisible(has_accounts)
        self._recent_label.setVisible(has_accounts)
        self._new_transaction.setEnabled(has_accounts)
        if has_accounts:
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
        self._metric_cards = []
        totals: dict[str, Money] = {}
        for _account, balance in balances:
            current = totals.get(balance.currency.code)
            totals[balance.currency.code] = balance if current is None else current + balance
        lead = self._lead_currency(balances)
        for code, total in sorted(totals.items(), key=lambda item: (item[0] != lead, item[0])):
            count = sum(balance.currency.code == code for _account, balance in balances)
            card = metric_card(
                f"Total {code}",
                format_money(total),
                f"overviewTotal{code}",
                detail="1 account" if count == 1 else f"{count} accounts",
                lead=code == lead,
            )
            self._metric_cards.append(card)
        self.relayout_metrics()

    def _lead_currency(self, balances: list[tuple[Account, Money]]) -> str:
        """Prefer the default currency, then the one most accounts use."""
        codes = [balance.currency.code for _account, balance in balances]
        default = self._context.settings.default_currency()
        if default in codes:
            return default
        return max(sorted(set(codes)), key=codes.count)

    def _fill_accounts(self, balances: list[tuple[Account, Money]]) -> None:
        tokens = self._context.theme_tokens()
        self._accounts.setRowCount(len(balances))
        for row, (account, balance) in enumerate(balances):
            glyph = account_icon(account.account_type, tokens)
            type_label = account_type_label(account.account_type)
            self._accounts.setItem(row, 0, table_cell(account.name, glyph=glyph))
            self._accounts.setItem(row, 1, table_cell(type_label, color=tokens.text_muted))
            self._accounts.setItem(row, 2, table_cell(format_money(balance), numeric=True))
        header = self._accounts.horizontalHeaderItem(2)
        if header is not None:
            header.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        _fit_table(self._accounts)

    def _fill_recent(self, history: list[LedgerTransaction]) -> None:
        self._recent.setRowCount(len(history))
        tokens = self._context.theme_tokens()
        for row, transaction in enumerate(history):
            voided = transaction.status is TransactionStatus.VOIDED
            occurred_on = format_date(transaction.occurred_on)
            cells = (
                table_cell(occurred_on, color=tokens.text_muted),
                table_cell(
                    transaction_type_label(transaction.transaction_type),
                    glyph=transaction_icon(transaction, tokens),
                ),
                table_cell(transaction.description or "—"),
                table_cell(
                    format_money(transaction.amount),
                    color=amount_color(transaction, tokens).name(),
                    numeric=True,
                    struck=voided,
                ),
            )
            for column, cell in enumerate(cells):
                self._recent.setItem(row, column, cell)
        header = self._recent.horizontalHeaderItem(3)
        if header is not None:
            header.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        _fit_table(self._recent)

    def _request_account(self) -> None:
        if self._account_handler is not None:
            self._account_handler()

    def _request_transaction(self) -> None:
        if self._transaction_handler is not None:
            self._transaction_handler()

    def _open_account_row(self, _row: int, _column: int) -> None:
        if self._open_accounts is not None:
            self._open_accounts()

    def _open_recent_row(self, _row: int, _column: int) -> None:
        if self._open_transactions is not None:
            self._open_transactions()


def _fit_table(table: QTableWidget) -> None:
    rows = max(table.rowCount(), 1)
    header = max(table.horizontalHeader().height(), scaled(38))
    row_height = table.verticalHeader().defaultSectionSize()
    table.setFixedHeight(header + rows * row_height + scaled(16))
