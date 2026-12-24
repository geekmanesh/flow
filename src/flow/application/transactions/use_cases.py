"""Transaction application services."""

from __future__ import annotations

from datetime import date

from flow.application.transactions.commands import (
    DepositCommand,
    RecordExpenseCommand,
    RecordIncomeCommand,
    TransferCommand,
    WithdrawCommand,
)
from flow.application.transactions.ports import LedgerUnitOfWork, LedgerUnitOfWorkFactory
from flow.core.clock import Clock
from flow.core.errors import InvariantViolation, NotFoundError
from flow.core.identity import EntityId
from flow.domain.accounts import Account
from flow.domain.errors import CurrencyMismatchError
from flow.domain.money import Money
from flow.domain.transactions import (
    LedgerTransaction,
    TransactionType,
    account_balance,
)


class TransactionService:
    """Post income, expenses, deposits, withdrawals, and transfers."""

    def __init__(self, uow_factory: LedgerUnitOfWorkFactory, clock: Clock) -> None:
        self._uow_factory = uow_factory
        self._clock = clock

    def record_income(self, command: RecordIncomeCommand) -> LedgerTransaction:
        return self._post_inflow(
            account_id=command.account_id,
            amount_major=command.amount_major,
            occurred_on=command.occurred_on,
            description=command.description,
            notes=command.notes,
            transaction_type=TransactionType.INCOME,
        )

    def deposit(self, command: DepositCommand) -> LedgerTransaction:
        return self._post_inflow(
            account_id=command.account_id,
            amount_major=command.amount_major,
            occurred_on=command.occurred_on,
            description=command.description,
            notes=command.notes,
            transaction_type=TransactionType.DEPOSIT,
        )

    def record_expense(self, command: RecordExpenseCommand) -> LedgerTransaction:
        return self._post_outflow(
            account_id=command.account_id,
            amount_major=command.amount_major,
            occurred_on=command.occurred_on,
            description=command.description,
            notes=command.notes,
            transaction_type=TransactionType.EXPENSE,
        )

    def withdraw(self, command: WithdrawCommand) -> LedgerTransaction:
        return self._post_outflow(
            account_id=command.account_id,
            amount_major=command.amount_major,
            occurred_on=command.occurred_on,
            description=command.description,
            notes=command.notes,
            transaction_type=TransactionType.WITHDRAWAL,
        )

    def transfer(self, command: TransferCommand) -> LedgerTransaction:
        with self._uow_factory() as uow:
            source = _require_active_account(uow, command.source_account_id)
            destination = _require_active_account(uow, command.destination_account_id)
            if source.currency != destination.currency:
                raise CurrencyMismatchError("Transfer accounts must use the same currency.")
            transaction = LedgerTransaction.post(
                transaction_type=TransactionType.TRANSFER,
                amount=Money.from_major(command.amount_major, source.currency),
                source_account_id=source.id,
                destination_account_id=destination.id,
                occurred_on=command.occurred_on,
                created_at=self._clock.now(),
                description=command.description,
                notes=command.notes,
            )
            uow.transactions.add(transaction)
            uow.commit()
            return transaction

    def balance(self, account_id: str) -> Money:
        with self._uow_factory() as uow:
            account = _require_account(uow, account_id)
            transactions = uow.transactions.list(account_id=account.id, include_voided=True)
            return account_balance(account, transactions)

    def history(
        self,
        *,
        account_id: str | None = None,
        transaction_type: TransactionType | None = None,
        start: date | None = None,
        end: date | None = None,
    ) -> list[LedgerTransaction]:
        with self._uow_factory() as uow:
            resolved = EntityId.from_string(account_id) if account_id is not None else None
            return uow.transactions.list(
                account_id=resolved,
                transaction_type=transaction_type,
                start=start,
                end=end,
                include_voided=True,
            )

    def _post_inflow(
        self,
        *,
        account_id: str,
        amount_major: str,
        occurred_on: date,
        description: str,
        notes: str,
        transaction_type: TransactionType,
    ) -> LedgerTransaction:
        with self._uow_factory() as uow:
            account = _require_active_account(uow, account_id)
            transaction = LedgerTransaction.post(
                transaction_type=transaction_type,
                amount=Money.from_major(amount_major, account.currency),
                destination_account_id=account.id,
                occurred_on=occurred_on,
                created_at=self._clock.now(),
                description=description,
                notes=notes,
            )
            uow.transactions.add(transaction)
            uow.commit()
            return transaction

    def _post_outflow(
        self,
        *,
        account_id: str,
        amount_major: str,
        occurred_on: date,
        description: str,
        notes: str,
        transaction_type: TransactionType,
    ) -> LedgerTransaction:
        with self._uow_factory() as uow:
            account = _require_active_account(uow, account_id)
            transaction = LedgerTransaction.post(
                transaction_type=transaction_type,
                amount=Money.from_major(amount_major, account.currency),
                source_account_id=account.id,
                occurred_on=occurred_on,
                created_at=self._clock.now(),
                description=description,
                notes=notes,
            )
            uow.transactions.add(transaction)
            uow.commit()
            return transaction


def _require_account(uow: LedgerUnitOfWork, account_id: str) -> Account:
    account = uow.accounts.get(EntityId.from_string(account_id))
    if account is None:
        raise NotFoundError("Account was not found.")
    return account


def _require_active_account(uow: LedgerUnitOfWork, account_id: str) -> Account:
    account = _require_account(uow, account_id)
    if account.archived:
        raise InvariantViolation("Archived accounts cannot receive new transactions.")
    return account
