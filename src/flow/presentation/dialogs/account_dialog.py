"""Create or edit an account."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QVBoxLayout,
    QWidget,
)

from flow.application.accounts.commands import CreateAccountCommand, UpdateAccountCommand
from flow.core.errors import FlowError
from flow.domain.accounts import Account, AccountType
from flow.domain.currency import Currency, registered_currency_codes
from flow.domain.money import Money
from flow.presentation.design.scale import scaled
from flow.presentation.formatters import ACCOUNT_TYPE_LABELS, parse_amount_text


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
        self.setMinimumWidth(scaled(460))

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
        self._description.setFixedHeight(scaled(88))
        self._error = QLabel()
        self._error.setObjectName("formError")
        self._error.setWordWrap(True)
        self._error.hide()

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
        form.setSpacing(scaled(10))
        form.addRow("Name", self._name)
        form.addRow("Type", self._type)
        form.addRow("Currency", self._currency)
        form.addRow("Opening balance", self._opening)
        form.addRow("Description", self._description)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        save = buttons.button(QDialogButtonBox.StandardButton.Save)
        save.setText("Save changes" if account is not None else "Create account")
        save.setProperty("kind", "primary")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(scaled(20), scaled(20), scaled(20), scaled(20))
        layout.setSpacing(scaled(14))
        layout.addLayout(form)
        layout.addWidget(self._error)
        layout.addWidget(buttons)
        self._name.setFocus()

    def accept(self) -> None:
        error = self._validation_error()
        if error is not None:
            self._error.setText(error)
            self._error.show()
            return
        super().accept()

    def create_command(self) -> CreateAccountCommand:
        account_type = self._type.currentData()
        if not isinstance(account_type, AccountType):
            account_type = AccountType.CASH
        return CreateAccountCommand(
            name=self._name.text(),
            account_type=account_type,
            currency_code=str(self._currency.currentData()),
            opening_balance_major=parse_amount_text(self._opening.text()) or "0",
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

    def _validation_error(self) -> str | None:
        name = self._name.text().strip()
        if not name:
            return "Enter an account name."
        if len(name) > 80:
            return "Account name must be 80 characters or fewer."
        if self._account is not None:
            return None
        try:
            currency = Currency.from_code(str(self._currency.currentData()))
            Money.from_major(parse_amount_text(self._opening.text()) or "0", currency)
        except FlowError as exc:
            return str(exc)
        return None
