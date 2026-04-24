from config.database import async_session_factory
from contracts.ordering.queries import GetOrderQuery
from contracts.ordering.dto import OrderDTO
from contexts.ordering.infrastructure.repositories import SqlAlchemyOrderRepository


async def _handle_get_order(query: GetOrderQuery) -> OrderDTO | None:
    """Bus entry point. Resolves dependencies and calls application service."""
    async with async_session_factory() as session:
        repo = SqlAlchemyOrderRepository(session)
        order = await repo.get(query.order_id)
        if order is None:
            return None
        return OrderDTO(
            order_id=str(order.id),
            user_id=order.user_id,
            items=tuple(item.product_id for item in order.items),
            status=type(order).__name__,
            created_at=getattr(order, "placed_at", None),
        )


QUERY_HANDLERS = {
    GetOrderQuery: _handle_get_order,
}
