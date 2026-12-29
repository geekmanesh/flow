"""Create or edit a ledger transaction."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QVBoxLayout,
    QWidget,
)

from flow.application.transactions.commands import (
    DepositCommand,
    EditTransactionCommand,
    RecordExpenseCommand,
    RecordIncomeCommand,
    TransferCommand,
    WithdrawCommand,
)
from flow.core.errors import FlowError
from flow.domain.accounts import Account
from flow.domain.money import Money
from flow.domain.transactions import LedgerTransaction, TransactionType
from flow.presentation.design.scale import scaled
from flow.presentation.formatters import TRANSACTION_TYPE_LABELS, parse_amount_text

_CREATE_TYPES = (
    TransactionType.EXPENSE,
    TransactionType.INCOME,
    TransactionType.TRANSFER,
    TransactionType.DEPOSIT,
    TransactionType.WITHDRAWAL,
)


class TransactionDialog(QDialog):
    """Collect transaction fields for posting or correction."""

    def __init__(
        self,
        parent: QWidget,
        *,
        accounts: list[Account],
        transaction: LedgerTransaction | None = None,
    ) -> None:
        super().__init__(parent)
        self._accounts = {str(account.id): account for account in accounts}
        self._transaction = transaction
        self.setWindowTitle("Edit transaction" if transaction is not None else "New transaction")
        self.setMinimumWidth(scaled(480))

        self._type = QComboBox()
        self._type.setObjectName("transactionType")
        for transaction_type in _CREATE_TYPES:
            self._type.addItem(TRANSACTION_TYPE_LABELS[transaction_type], transaction_type)
        self._account = QComboBox()
        self._account.setObjectName("transactionAccount")
        self._destination = QComboBox()
        self._destination.setObjectName("transactionDestination")
        for account in accounts:
            label = f"{account.name} ({account.currency.code})"
            self._account.addItem(label, str(account.id))
            self._destination.addItem(label, str(account.id))
        self._amount = QLineEdit()
        self._amount.setObjectName("transactionAmount")
        self._amount.setPlaceholderText("0.00")
        self._date = QDateEdit()
        self._date.setObjectName("transactionDate")
        self._date.setCalendarPopup(True)
        self._date.setDisplayFormat("dd MMM yyyy")
        self._date.setDate(QDate.currentDate())
        self._description = QLineEdit()
        self._description.setObjectName("transactionDescription")
        self._notes = QPlainTextEdit()
        self._notes.setObjectName("transactionNotes")
        self._notes.setFixedHeight(scaled(80))
        self._error = QLabel()
        self._error.setObjectName("formError")
        self._error.setWordWrap(True)
        self._error.hide()

        self._form = QFormLayout()
        self._form.setSpacing(scaled(10))
        self._form.addRow("Type", self._type)
        self._form.addRow("Account", self._account)
        self._form.addRow("To account", self._destination)
        self._form.addRow("Amount", self._amount)
        self._form.addRow("Date", self._date)
        self._form.addRow("Description", self._description)
        self._form.addRow("Notes", self._notes)

        if transaction is not None:
            self._load(transaction)
            self._type.setEnabled(False)

        self._type.currentIndexChanged.connect(self._sync_fields)
        self._sync_fields()

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        save = buttons.button(QDialogButtonBox.StandardButton.Save)
        save.setText("Save changes" if transaction is not None else "Record transaction")
        save.setProperty("kind", "primary")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(scaled(20), scaled(20), scaled(20), scaled(20))
        layout.setSpacing(scaled(14))
        layout.addLayout(self._form)
        layout.addWidget(self._error)
        layout.addWidget(buttons)
        self._amount.setFocus()

    def accept(self) -> None:
        error = self._validation_error()
        if error is not None:
            self._error.setText(error)
            self._error.show()
            return
        super().accept()

    def selected_type(self) -> TransactionType:
        value = self._type.currentData()
        if isinstance(value, TransactionType):
            return value
        return TransactionType.EXPENSE

    def occurred_on(self) -> date:
        qdate = self._date.date()
        return date(qdate.year(), qdate.month(), qdate.day())

    def income_command(self) -> RecordIncomeCommand:
        return RecordIncomeCommand(
            account_id=self._account_id(),
            amount_major=self._amount_text(),
            occurred_on=self.occurred_on(),
            description=self._description.text(),
            notes=self._notes.toPlainText(),
        )

    def expense_command(self) -> RecordExpenseCommand:
        return RecordExpenseCommand(
            account_id=self._account_id(),
            amount_major=self._amount_text(),
            occurred_on=self.occurred_on(),
            description=self._description.text(),
            notes=self._notes.toPlainText(),
        )

    def deposit_command(self) -> DepositCommand:
        return DepositCommand(
            account_id=self._account_id(),
            amount_major=self._amount_text(),
            occurred_on=self.occurred_on(),
            description=self._description.text(),
            notes=self._notes.toPlainText(),
        )

    def withdraw_command(self) -> WithdrawCommand:
        return WithdrawCommand(
            account_id=self._account_id(),
            amount_major=self._amount_text(),
            occurred_on=self.occurred_on(),
            description=self._description.text(),
            notes=self._notes.toPlainText(),
        )

    def transfer_command(self) -> TransferCommand:
        return TransferCommand(
            source_account_id=self._account_id(),
            destination_account_id=str(self._destination.currentData()),
            amount_major=self._amount_text(),
            occurred_on=self.occurred_on(),
            description=self._description.text(),
            notes=self._notes.toPlainText(),
        )

    def edit_command(self) -> EditTransactionCommand:
        if self._transaction is None:
            raise RuntimeError("Edit requires an existing transaction.")
        source = None
        destination = None
        if self._transaction.transaction_type is TransactionType.TRANSFER:
            source = self._account_id()
            destination = str(self._destination.currentData())
        elif self._transaction.source_account_id is not None:
            source = self._account_id()
        else:
            destination = self._account_id()
        return EditTransactionCommand(
            transaction_id=str(self._transaction.id),
            amount_major=self._amount_text(),
            occurred_on=self.occurred_on(),
            description=self._description.text(),
            notes=self._notes.toPlainText(),
            source_account_id=source,
            destination_account_id=destination,
        )

    def _amount_text(self) -> str:
        return parse_amount_text(self._amount.text())

    def _account_id(self) -> str:
        return str(self._account.currentData())

    def _load(self, transaction: LedgerTransaction) -> None:
        index = self._type.findData(transaction.transaction_type)
        if index >= 0:
            self._type.setCurrentIndex(index)
        account_id = transaction.source_account_id or transaction.destination_account_id
        if account_id is not None:
            account_index = self._account.findData(str(account_id))
            if account_index >= 0:
                self._account.setCurrentIndex(account_index)
        if transaction.destination_account_id is not None:
            destination_index = self._destination.findData(str(transaction.destination_account_id))
            if destination_index >= 0:
                self._destination.setCurrentIndex(destination_index)
        self._amount.setText(str(transaction.amount.to_major()))
        self._date.setDate(
            QDate(
                transaction.occurred_on.year,
                transaction.occurred_on.month,
                transaction.occurred_on.day,
            )
        )
        self._description.setText(transaction.description)
        self._notes.setPlainText(transaction.notes)

    def _sync_fields(self) -> None:
        is_transfer = self.selected_type() is TransactionType.TRANSFER
        self._destination.setVisible(is_transfer)
        label = self._form.labelForField(self._destination)
        if label is not None:
            label.setVisible(is_transfer)
        account_label = self._form.labelForField(self._account)
        if isinstance(account_label, QLabel):
            account_label.setText("From account" if is_transfer else "Account")

    def _validation_error(self) -> str | None:
        account = self._accounts.get(self._account_id())
        if account is None:
            return "Choose an account."
        try:
            amount = Money.from_major(self._amount_text(), account.currency)
        except FlowError as exc:
            return str(exc)
        if not amount.is_positive:
            return "Amount must be greater than zero."
        if self.selected_type() is TransactionType.TRANSFER:
            destination_id = str(self._destination.currentData())
            if destination_id == self._account_id():
                return "Choose two different accounts for a transfer."
            destination = self._accounts.get(destination_id)
            if destination is None:
                return "Choose a destination account."
            if destination.currency != account.currency:
                return "Transfers need two accounts in the same currency."
        return None
