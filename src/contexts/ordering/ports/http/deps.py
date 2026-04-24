from collections.abc import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from config.database import get_session
from config.buses import get_event_bus
from contexts.ordering.domain.repositories import OrderRepository
from contexts.ordering.infrastructure.repositories import SqlAlchemyOrderRepository
from shared.infrastructure.event_bus import EventBus


async def get_order_repo(
    session: AsyncSession = Depends(get_session),
) -> AsyncGenerator[OrderRepository, None]:
    yield SqlAlchemyOrderRepository(session)


# Re-export bus providers for this context's router
get_ordering_event_bus = get_event_bus
