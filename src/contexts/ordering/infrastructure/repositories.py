from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from contexts.ordering.domain.repositories import OrderRepository
from src.contexts.ordering.domain.entities import Order
from contexts.ordering.infrastructure.orm_models import OrderModel
from src.contexts.ordering.domain.value_objects import OrderId


class SqlAlchemyOrderRepository(OrderRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, order_id: OrderId) -> Order | None:
        stmt = select(OrderModel).where(OrderModel.id == order_id.value)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return model.to_domain()

    async def save(self, order: Order) -> None:
        model = OrderModel.from_domain(order)
        async with self._session.begin():
            await self._session.merge(model)
