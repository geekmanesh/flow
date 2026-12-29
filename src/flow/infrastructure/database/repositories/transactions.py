"""SQLite transaction repository."""

from __future__ import annotations

import json
import sqlite3
from datetime import date, datetime

from flow.core.errors import DatabaseError
from flow.core.identity import EntityId
from flow.domain.currency import Currency
from flow.domain.money import Money
from flow.domain.transactions import LedgerTransaction, TransactionStatus, TransactionType
from flow.infrastructure.database.repositories.base import SqliteRepository


class SqliteTransactionRepository:
    """Persist ledger transactions in SQLite."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = SqliteRepository(connection)

    def get(self, transaction_id: EntityId) -> LedgerTransaction | None:
        row = self._db.fetch_one(
            "SELECT * FROM transactions WHERE id = ?",
            (str(transaction_id),),
        )
        if row is None:
            return None
        return self._to_transaction(row)

    def add(self, transaction: LedgerTransaction) -> None:
        self._insert(transaction)
        self._write_tags(transaction)
        self._audit(
            transaction,
            action="created",
            previous_state=None,
            occurred_at=transaction.created_at,
        )

    def save(
        self,
        transaction: LedgerTransaction,
        *,
        occurred_at: datetime,
        action: str = "updated",
    ) -> None:
        existing = self.get(transaction.id)
        if existing is None:
            raise DatabaseError("Transaction could not be updated.")
        previous_state = serialize_transaction(existing)
        cursor = self._db.execute(
            """
            UPDATE transactions
            SET transaction_type = ?, amount_minor = ?, currency = ?,
                source_account_id = ?, destination_account_id = ?,
                category_id = ?, contact_id = ?, description = ?, notes = ?,
                occurred_on = ?, created_at = ?, status = ?
            WHERE id = ?
            """,
            (*_transaction_values(transaction), str(transaction.id)),
        )
        if cursor.rowcount != 1:
            raise DatabaseError("Transaction could not be updated.")
        self._db.execute(
            "DELETE FROM transaction_tags WHERE transaction_id = ?",
            (str(transaction.id),),
        )
        self._write_tags(transaction)
        self._audit(
            transaction,
            action=action,
            previous_state=previous_state,
            occurred_at=occurred_at,
        )

    def list(
        self,
        *,
        account_id: EntityId | None = None,
        transaction_type: TransactionType | None = None,
        start: date | None = None,
        end: date | None = None,
        include_voided: bool = True,
    ) -> list[LedgerTransaction]:
        clauses: list[str] = []
        parameters: list[object] = []
        if account_id is not None:
            clauses.append("(source_account_id = ? OR destination_account_id = ?)")
            parameters.extend([str(account_id), str(account_id)])
        if transaction_type is not None:
            clauses.append("transaction_type = ?")
            parameters.append(transaction_type.value)
        if start is not None:
            clauses.append("occurred_on >= ?")
            parameters.append(start.isoformat())
        if end is not None:
            clauses.append("occurred_on <= ?")
            parameters.append(end.isoformat())
        if not include_voided:
            clauses.append("status = ?")
            parameters.append(TransactionStatus.POSTED.value)

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self._db.fetch_all(
            f"SELECT * FROM transactions {where} ORDER BY occurred_on, created_at, id",
            parameters,
        )
        return [self._to_transaction(row) for row in rows]

    def _insert(self, transaction: LedgerTransaction) -> None:
        self._db.execute(
            """
            INSERT INTO transactions (
                id, transaction_type, amount_minor, currency,
                source_account_id, destination_account_id, category_id, contact_id,
                description, notes, occurred_on, created_at, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (str(transaction.id), *_transaction_values(transaction)),
        )

    def _write_tags(self, transaction: LedgerTransaction) -> None:
        for tag in transaction.tags:
            self._db.execute(
                "INSERT INTO transaction_tags (transaction_id, tag) VALUES (?, ?)",
                (str(transaction.id), tag),
            )

    def _tags_for(self, transaction_id: str) -> tuple[str, ...]:
        rows = self._db.fetch_all(
            "SELECT tag FROM transaction_tags WHERE transaction_id = ? ORDER BY tag",
            (transaction_id,),
        )
        return tuple(str(row["tag"]) for row in rows)

    def _to_transaction(self, row: sqlite3.Row) -> LedgerTransaction:
        currency = Currency.from_code(str(row["currency"]))
        transaction_id = str(row["id"])
        return LedgerTransaction(
            id=EntityId.from_string(transaction_id),
            transaction_type=TransactionType(str(row["transaction_type"])),
            amount=Money.from_minor(int(row["amount_minor"]), currency),
            source_account_id=_optional_id(row["source_account_id"]),
            destination_account_id=_optional_id(row["destination_account_id"]),
            description=str(row["description"]),
            occurred_on=date.fromisoformat(str(row["occurred_on"])),
            created_at=datetime.fromisoformat(str(row["created_at"])),
            category_id=_optional_id(row["category_id"]),
            contact_id=_optional_id(row["contact_id"]),
            notes=str(row["notes"]),
            tags=self._tags_for(transaction_id),
            status=TransactionStatus(str(row["status"])),
        )

    def _audit(
        self,
        transaction: LedgerTransaction,
        *,
        action: str,
        previous_state: str | None,
        occurred_at: datetime,
    ) -> None:
        self._db.execute(
            """
            INSERT INTO ledger_audit (
                id, entity_type, entity_id, action, previous_state, new_state, occurred_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(EntityId.new()),
                "transaction",
                str(transaction.id),
                action,
                previous_state,
                serialize_transaction(transaction),
                occurred_at.isoformat(),
            ),
        )


def serialize_transaction(transaction: LedgerTransaction) -> str:
    """Serialize a transaction for the audit log without extra formatting."""
    payload = {
        "id": str(transaction.id),
        "type": transaction.transaction_type.value,
        "amount_minor": transaction.amount.amount_minor,
        "currency": transaction.amount.currency.code,
        "source_account_id": _optional_str(transaction.source_account_id),
        "destination_account_id": _optional_str(transaction.destination_account_id),
        "status": transaction.status.value,
        "occurred_on": transaction.occurred_on.isoformat(),
        "category_id": _optional_str(transaction.category_id),
        "contact_id": _optional_str(transaction.contact_id),
        "description": transaction.description,
        "notes": transaction.notes,
        "tags": sorted(transaction.tags),
    }
    return json.dumps(payload, separators=(",", ":"), sort_keys=True)


def _transaction_values(transaction: LedgerTransaction) -> tuple[object, ...]:
    return (
        transaction.transaction_type.value,
        transaction.amount.amount_minor,
        transaction.amount.currency.code,
        _optional_str(transaction.source_account_id),
        _optional_str(transaction.destination_account_id),
        _optional_str(transaction.category_id),
        _optional_str(transaction.contact_id),
        transaction.description,
        transaction.notes,
        transaction.occurred_on.isoformat(),
        transaction.created_at.isoformat(),
        transaction.status.value,
    )


def _optional_id(value: object) -> EntityId | None:
    if value is None:
        return None
    return EntityId.from_string(str(value))


def _optional_str(value: EntityId | None) -> str | None:
    if value is None:
        return None
    return str(value)
