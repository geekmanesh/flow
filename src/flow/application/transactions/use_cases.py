"""Transaction application services."""

from __future__ import annotations

from datetime import date

from flow.application.transactions.commands import (
    DepositCommand,
    EditTransactionCommand,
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
    """Post, correct, void, and query ledger transactions."""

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

    def get(self, transaction_id: str) -> LedgerTransaction:
        with self._uow_factory() as uow:
            return _require_transaction(uow, transaction_id)

    def edit(self, command: EditTransactionCommand) -> LedgerTransaction:
        with self._uow_factory() as uow:
            transaction = _require_transaction(uow, command.transaction_id)
            source_id = _resolve_account_id(
                command.source_account_id,
                transaction.source_account_id,
            )
            destination_id = _resolve_account_id(
                command.destination_account_id,
                transaction.destination_account_id,
            )
            _validate_edit_accounts(uow, transaction, source_id, destination_id)
            transaction.replace_details(
                amount=Money.from_major(command.amount_major, transaction.amount.currency),
                occurred_on=command.occurred_on,
                description=command.description,
                notes=command.notes,
                source_account_id=source_id,
                destination_account_id=destination_id,
                category_id=transaction.category_id,
                contact_id=transaction.contact_id,
                tags=transaction.tags if command.tags is None else command.tags,
            )
            uow.transactions.save(transaction, occurred_at=self._clock.now())
            uow.commit()
            return transaction

    def void(self, transaction_id: str) -> LedgerTransaction:
        with self._uow_factory() as uow:
            transaction = _require_transaction(uow, transaction_id)
            transaction.void()
            uow.transactions.save(
                transaction,
                occurred_at=self._clock.now(),
                action="voided",
            )
            uow.commit()
            return transaction

    def balance(self, account_id: str) -> Money:
        with self._uow_factory() as uow:
            account = _require_account(uow, account_id)
            transactions = uow.transactions.list(account_id=account.id, include_voided=True)
            return account_balance(account, transactions)

    def list_balances(self, *, include_archived: bool = False) -> list[tuple[Account, Money]]:
        with self._uow_factory() as uow:
            accounts = uow.accounts.list(include_archived=include_archived)
            balances: list[tuple[Account, Money]] = []
            for account in accounts:
                transactions = uow.transactions.list(account_id=account.id, include_voided=True)
                balances.append((account, account_balance(account, transactions)))
            return balances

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


def _require_transaction(uow: LedgerUnitOfWork, transaction_id: str) -> LedgerTransaction:
    transaction = uow.transactions.get(EntityId.from_string(transaction_id))
    if transaction is None:
        raise NotFoundError("Transaction was not found.")
    return transaction


def _resolve_account_id(value: str | None, fallback: EntityId | None) -> EntityId | None:
    if value is None:
        return fallback
    return EntityId.from_string(value)


def _validate_edit_accounts(
    uow: LedgerUnitOfWork,
    transaction: LedgerTransaction,
    source_id: EntityId | None,
    destination_id: EntityId | None,
) -> None:
    original = {transaction.source_account_id, transaction.destination_account_id}
    for account_id in (source_id, destination_id):
        if account_id is None:
            continue
        account = uow.accounts.get(account_id)
        if account is None:
            raise NotFoundError("Account was not found.")
        if account.currency != transaction.amount.currency:
            raise CurrencyMismatchError("Transaction currency must match the account currency.")
        if account.archived and account_id not in original:
            raise InvariantViolation("Archived accounts cannot receive new transactions.")
