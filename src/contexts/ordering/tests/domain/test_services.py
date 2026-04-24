import pytest

from contexts.ordering.domain.errors import EmptyOrderItems, OrderAlreadyCancelled
from contexts.ordering.domain.services import create_draft, place_order, cancel_order
from src.contexts.ordering.domain.entities import (
    DraftOrder,
    PlacedOrder,
    CancelledOrder,
)
from src.contexts.ordering.domain.value_objects import OrderItem


class TestCreateDraft:
    def test_creates_draft_with_items(self) -> None:
        items = (OrderItem(product_id="p1", quantity=2),)
        draft = create_draft(user_id="u1", items=items)

        assert isinstance(draft, DraftOrder)
        assert draft.user_id == "u1"
        assert draft.items == items

    def test_raises_on_empty_items(self) -> None:
        with pytest.raises(EmptyOrderItems):
            create_draft(user_id="u1", items=())


class TestPlaceOrder:
    def test_transitions_draft_to_placed(self) -> None:
        items = (OrderItem(product_id="p1", quantity=1),)
        draft = create_draft(user_id="u1", items=items)
        placed = place_order(draft)

        assert isinstance(placed, PlacedOrder)
        assert placed.id == draft.id
        assert placed.placed_at is not None


class TestCancelOrder:
    def test_transitions_placed_to_cancelled(self) -> None:
        items = (OrderItem(product_id="p1", quantity=1),)
        draft = create_draft(user_id="u1", items=items)
        placed = place_order(draft)
        cancelled = cancel_order(placed, reason="changed mind")

        assert isinstance(cancelled, CancelledOrder)
        assert cancelled.reason == "changed mind"
        assert cancelled.cancelled_at is not None
