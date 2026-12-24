"""Account application services."""

from __future__ import annotations

from flow.application.accounts.commands import CreateAccountCommand, UpdateAccountCommand
from flow.application.accounts.ports import AccountsUnitOfWorkFactory
from flow.core.clock import Clock
from flow.core.errors import NotFoundError
from flow.core.identity import EntityId
from flow.domain.accounts import Account
from flow.domain.currency import Currency
from flow.domain.money import Money


class AccountService:
    """Create, update, archive, and list accounts."""

    def __init__(self, uow_factory: AccountsUnitOfWorkFactory, clock: Clock) -> None:
        self._uow_factory = uow_factory
        self._clock = clock

    def create(self, command: CreateAccountCommand) -> Account:
        currency = Currency.from_code(command.currency_code)
        account = Account.open(
            name=command.name,
            account_type=command.account_type,
            currency=currency,
            opening_balance=Money.from_major(command.opening_balance_major, currency),
            created_at=self._clock.now(),
            description=command.description,
        )
        with self._uow_factory() as uow:
            uow.accounts.add(account)
            uow.commit()
        return account

    def update(self, command: UpdateAccountCommand) -> Account:
        account_id = EntityId.from_string(command.account_id)
        with self._uow_factory() as uow:
            account = uow.accounts.get(account_id)
            if account is None:
                raise NotFoundError("Account was not found.")
            account.rename(command.name)
            account.update_description(command.description)
            uow.accounts.save(account)
            uow.commit()
            return account

    def archive(self, account_id: str) -> Account:
        return self._set_archived(account_id, archived=True)

    def restore(self, account_id: str) -> Account:
        return self._set_archived(account_id, archived=False)

    def get(self, account_id: str) -> Account:
        with self._uow_factory() as uow:
            account = uow.accounts.get(EntityId.from_string(account_id))
            if account is None:
                raise NotFoundError("Account was not found.")
            return account

    def list(self, *, include_archived: bool = False) -> list[Account]:
        with self._uow_factory() as uow:
            return uow.accounts.list(include_archived=include_archived)

    def _set_archived(self, account_id: str, *, archived: bool) -> Account:
        with self._uow_factory() as uow:
            account = uow.accounts.get(EntityId.from_string(account_id))
            if account is None:
                raise NotFoundError("Account was not found.")
            if archived:
                account.archive()
            else:
                account.restore()
            uow.accounts.save(account)
            uow.commit()
            return account
