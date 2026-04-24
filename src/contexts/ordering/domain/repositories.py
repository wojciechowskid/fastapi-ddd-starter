from abc import ABC, abstractmethod

from src.contexts.ordering.domain.entities import Order
from src.contexts.ordering.domain.value_objects import OrderId


class OrderRepository(ABC):
    @abstractmethod
    async def get(self, order_id: OrderId) -> Order | None: ...

    @abstractmethod
    async def save(self, order: Order) -> None: ...
