from contracts.ordering.commands import PlaceOrderCommand, CancelOrderCommand
from contracts.ordering.dto import OrderDTO
from contracts.ordering.events import OrderPlaced, OrderCancelled
from contexts.ordering.domain.entities import CancelledOrder, PlacedOrder
from contexts.ordering.domain.errors import OrderNotFound
from contexts.ordering.domain.repositories import OrderRepository
from contexts.ordering.domain.services import create_draft, place_order, cancel_order
from shared.domain.interfaces import EventBus
from src.contexts.ordering.domain.value_objects import OrderItem


async def handle_place_order(
    cmd: PlaceOrderCommand,
    repo: OrderRepository,
    event_bus: EventBus,
) -> OrderDTO:
    items = tuple(OrderItem(product_id=item, quantity=1) for item in cmd.items)
    draft = create_draft(user_id=cmd.user_id, items=items)
    placed = place_order(draft)
    await repo.save(placed)
    await event_bus.emit(
        OrderPlaced(
            order_id=str(placed.id),
            user_id=placed.user_id,
            placed_at=placed.placed_at,
        )
    )
    return _to_dto(placed)


async def handle_cancel_order(
    cmd: CancelOrderCommand,
    repo: OrderRepository,
    event_bus: EventBus,
) -> OrderDTO:
    order = await repo.get_placed(cmd.order_id)
    if order is None:
        raise OrderNotFound(cmd.order_id)
    cancelled = cancel_order(order, reason=cmd.reason)
    await repo.save(cancelled)
    await event_bus.emit(
        OrderCancelled(
            order_id=str(cancelled.id),
            reason=cancelled.reason,
            cancelled_at=cancelled.cancelled_at,
        )
    )
    return _to_dto(cancelled)


def _to_dto(order: PlacedOrder | CancelledOrder) -> OrderDTO:
    return OrderDTO(
        order_id=str(order.id),
        user_id=order.user_id,
        items=tuple(item.product_id for item in order.items),
        status=type(order).__name__,
        created_at=order.placed_at,
    )
