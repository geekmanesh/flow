from __future__ import annotations

from types import TracebackType

from flow.core.interfaces.unit_of_work import UnitOfWork


class InMemoryUnitOfWork:
    def __init__(self) -> None:
        self.committed = False
        self.rolled_back = False

    def __enter__(self) -> InMemoryUnitOfWork:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if exc_type is not None:
            self.rollback()

    def commit(self) -> None:
        self.committed = True

    def rollback(self) -> None:
        self.rolled_back = True


def test_in_memory_unit_of_work_matches_protocol() -> None:
    unit_of_work: UnitOfWork = InMemoryUnitOfWork()
    with unit_of_work:
        unit_of_work.commit()
    assert isinstance(unit_of_work, InMemoryUnitOfWork)
    assert unit_of_work.committed is True
    assert unit_of_work.rolled_back is False


def test_unit_of_work_rolls_back_on_error() -> None:
    unit_of_work = InMemoryUnitOfWork()
    try:
        with unit_of_work:
            raise RuntimeError("boom")
    except RuntimeError:
        pass
    assert unit_of_work.rolled_back is True
