from datetime import datetime, timezone

from contexts.ordering.domain.errors import EmptyOrderItems, OrderAlreadyCancelled
from src.contexts.ordering.domain.entities import (
    CancelledOrder,
    DraftOrder,
    PlacedOrder,
)
from src.contexts.ordering.domain.value_objects import OrderId, OrderItem


def create_draft(user_id: str, items: tuple[OrderItem, ...]) -> DraftOrder:
    if not items:
        raise EmptyOrderItems()
    return DraftOrder(id=OrderId(), user_id=user_id, items=items)


def place_order(draft: DraftOrder) -> PlacedOrder:
    return PlacedOrder(
        id=draft.id,
        user_id=draft.user_id,
        items=draft.items,
        placed_at=datetime.now(timezone.utc),
    )


def cancel_order(order: PlacedOrder, reason: str) -> CancelledOrder:
    if isinstance(order, CancelledOrder):
        raise OrderAlreadyCancelled(str(order.id))
    return CancelledOrder(
        id=order.id,
        user_id=order.user_id,
        items=order.items,
        placed_at=order.placed_at,
        cancelled_at=datetime.now(timezone.utc),
        reason=reason,
    )
