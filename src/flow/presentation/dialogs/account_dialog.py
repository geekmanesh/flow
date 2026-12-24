"""Create or edit an account."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QPlainTextEdit,
    QVBoxLayout,
    QWidget,
)

from flow.application.accounts.commands import CreateAccountCommand, UpdateAccountCommand
from flow.domain.accounts import Account, AccountType
from flow.domain.currency import registered_currency_codes
from flow.presentation.formatters import ACCOUNT_TYPE_LABELS


class AccountDialog(QDialog):
    """Collect account fields for create or edit."""

    def __init__(
        self,
        parent: QWidget,
        *,
        default_currency: str,
        account: Account | None = None,
    ) -> None:
        super().__init__(parent)
        self._account = account
        self.setWindowTitle("Edit account" if account is not None else "New account")
        self.setMinimumWidth(420)

        self._name = QLineEdit()
        self._name.setObjectName("accountName")
        self._name.setPlaceholderText("Cash, checking, wallet")
        self._type = QComboBox()
        self._type.setObjectName("accountType")
        for account_type, label in ACCOUNT_TYPE_LABELS.items():
            self._type.addItem(label, account_type)
        self._currency = QComboBox()
        self._currency.setObjectName("accountCurrency")
        for code in registered_currency_codes():
            self._currency.addItem(code, code)
        self._opening = QLineEdit()
        self._opening.setObjectName("accountOpening")
        self._opening.setPlaceholderText("0.00")
        self._description = QPlainTextEdit()
        self._description.setObjectName("accountDescription")
        self._description.setFixedHeight(80)

        if account is None:
            index = self._currency.findData(default_currency)
            if index >= 0:
                self._currency.setCurrentIndex(index)
            self._opening.setText("0.00")
        else:
            self._name.setText(account.name)
            type_index = self._type.findData(account.account_type)
            if type_index >= 0:
                self._type.setCurrentIndex(type_index)
            currency_index = self._currency.findData(account.currency.code)
            if currency_index >= 0:
                self._currency.setCurrentIndex(currency_index)
            self._opening.setText(str(account.opening_balance.to_major()))
            self._description.setPlainText(account.description)
            self._type.setEnabled(False)
            self._currency.setEnabled(False)
            self._opening.setEnabled(False)

        form = QFormLayout()
        form.addRow("Name", self._name)
        form.addRow("Type", self._type)
        form.addRow("Currency", self._currency)
        form.addRow("Opening balance", self._opening)
        form.addRow("Description", self._description)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def create_command(self) -> CreateAccountCommand:
        account_type = self._type.currentData()
        if not isinstance(account_type, AccountType):
            account_type = AccountType.CASH
        return CreateAccountCommand(
            name=self._name.text(),
            account_type=account_type,
            currency_code=str(self._currency.currentData()),
            opening_balance_major=self._opening.text().strip() or "0",
            description=self._description.toPlainText(),
        )

    def update_command(self) -> UpdateAccountCommand:
        if self._account is None:
            raise RuntimeError("Update requires an existing account.")
        return UpdateAccountCommand(
            account_id=str(self._account.id),
            name=self._name.text(),
            description=self._description.toPlainText(),
        )
