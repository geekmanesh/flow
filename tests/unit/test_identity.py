from uuid import UUID

import pytest

from flow.core.errors import ValidationError
from flow.core.identity import EntityId


def test_new_identity_is_unique() -> None:
    first = EntityId.new()
    second = EntityId.new()
    assert first != second
    assert isinstance(first.value, UUID)


def test_identity_round_trips_through_string() -> None:
    original = EntityId.new()
    restored = EntityId.from_string(str(original))
    assert restored == original


def test_invalid_identity_string_is_rejected() -> None:
    with pytest.raises(ValidationError, match="valid UUID"):
        EntityId.from_string("not-a-uuid")
