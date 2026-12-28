"""Read-only account and transaction details."""

from __future__ import annotations

from PySide6.QtWidgets import QDialog, QDialogButtonBox, QFrame, QVBoxLayout, QWidget

from flow.domain.accounts import Account
from flow.domain.money import Money
from flow.domain.transactions import LedgerTransaction, TransactionStatus
from flow.presentation.components.widgets import detail_row, styled_button
from flow.presentation.design.scale import scaled
from flow.presentation.formatters import (
    account_type_label,
    format_date,
    format_datetime,
    format_money,
    status_label,
    transaction_type_label,
)


class AccountDetailsDialog(QDialog):
    """Show one account and its current ledger balance."""

    def __init__(
        self,
        parent: QWidget,
        *,
        account: Account,
        balance: Money | None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(account.name)
        self.setMinimumWidth(scaled(440))
        self.edit_requested = False

        card = QFrame()
        card.setObjectName("detailsCard")
        body = QVBoxLayout(card)
        body.setContentsMargins(scaled(18), scaled(18), scaled(18), scaled(18))
        body.setSpacing(scaled(12))
        body.addWidget(detail_row("Name", account.name, "detailAccountName"))
        body.addWidget(
            detail_row("Type", account_type_label(account.account_type), "detailAccountType")
        )
        body.addWidget(detail_row("Currency", account.currency.code, "detailAccountCurrency"))
        body.addWidget(
            detail_row("Opening balance", format_money(account.opening_balance), "detailOpening")
        )
        current = format_money(balance) if balance is not None else "—"
        body.addWidget(detail_row("Current balance", current, "detailBalance"))
        body.addWidget(
            detail_row("Description", account.description or "—", "detailAccountDescription")
        )
        status = "Archived" if account.archived else "Active"
        body.addWidget(detail_row("Status", status, "detailAccountStatus"))
        body.addWidget(detail_row("Created", format_datetime(account.created_at), "detailCreated"))

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        close_button = buttons.button(QDialogButtonBox.StandardButton.Close)
        if close_button is not None:
            close_button.clicked.connect(self.reject)
        if not account.archived:
            edit = styled_button("Edit", "detailEditAccount", kind="primary")
            edit.clicked.connect(self._request_edit)
            buttons.addButton(edit, QDialogButtonBox.ButtonRole.ActionRole)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(scaled(20), scaled(20), scaled(20), scaled(20))
        layout.setSpacing(scaled(14))
        layout.addWidget(card)
        layout.addWidget(buttons)
        # Enter must never start an edit or a void.
        if close_button is not None:
            close_button.setDefault(True)
            close_button.setFocus()

    def _request_edit(self) -> None:
        self.edit_requested = True
        self.accept()


class TransactionDetailsDialog(QDialog):
    """Show one ledger transaction."""

    def __init__(
        self,
        parent: QWidget,
        *,
        transaction: LedgerTransaction,
        account_label: str,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Transaction details")
        self.setMinimumWidth(scaled(440))
        self.edit_requested = False
        self.void_requested = False

        card = QFrame()
        card.setObjectName("detailsCard")
        body = QVBoxLayout(card)
        body.setContentsMargins(scaled(18), scaled(18), scaled(18), scaled(18))
        body.setSpacing(scaled(12))
        body.addWidget(
            detail_row("Type", transaction_type_label(transaction.transaction_type), "detailType")
        )
        body.addWidget(detail_row("Amount", format_money(transaction.amount), "detailAmount"))
        body.addWidget(detail_row("Date", format_date(transaction.occurred_on), "detailDate"))
        body.addWidget(detail_row("Account", account_label, "detailAccount"))
        description = transaction.description or "—"
        body.addWidget(detail_row("Description", description, "detailDescription"))
        body.addWidget(detail_row("Notes", transaction.notes or "—", "detailNotes"))
        body.addWidget(detail_row("Status", status_label(transaction.status), "detailStatus"))
        body.addWidget(
            detail_row("Recorded", format_datetime(transaction.created_at), "detailRecorded")
        )

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        close_button = buttons.button(QDialogButtonBox.StandardButton.Close)
        if close_button is not None:
            close_button.clicked.connect(self.reject)
        if transaction.status is TransactionStatus.POSTED:
            edit = styled_button("Edit", "detailEditTransaction", kind="primary")
            edit.clicked.connect(self._request_edit)
            void = styled_button("Void", "detailVoidTransaction", kind="danger")
            void.clicked.connect(self._request_void)
            buttons.addButton(edit, QDialogButtonBox.ButtonRole.ActionRole)
            buttons.addButton(void, QDialogButtonBox.ButtonRole.DestructiveRole)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(scaled(20), scaled(20), scaled(20), scaled(20))
        layout.setSpacing(scaled(14))
        layout.addWidget(card)
        layout.addWidget(buttons)
        # Enter must never start an edit or a void.
        if close_button is not None:
            close_button.setDefault(True)
            close_button.setFocus()

    def _request_edit(self) -> None:
        self.edit_requested = True
        self.accept()

    def _request_void(self) -> None:
        self.void_requested = True
        self.accept()
