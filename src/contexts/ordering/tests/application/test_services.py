import pytest

from contracts.ordering.commands import PlaceOrderCommand
from contracts.ordering.dto import OrderDTO
from contexts.ordering.application.services import handle_place_order
from src.contexts.ordering.domain.entities import Order
from src.contexts.ordering.domain.value_objects import OrderId


class FakeOrderRepository:
    def __init__(self) -> None:
        self.saved: list[Order] = []

    async def get(self, order_id: OrderId) -> Order | None:
        for order in self.saved:
            if order.id == order_id:
                return order
        return None

    async def save(self, order: Order) -> None:
        self.saved.append(order)


class FakeEventBus:
    def __init__(self) -> None:
        self.emitted: list = []

    async def emit(self, event) -> None:
        self.emitted.append(event)


@pytest.mark.asyncio
async def test_place_order_creates_and_emits() -> None:
    repo = FakeOrderRepository()
    bus = FakeEventBus()
    cmd = PlaceOrderCommand(user_id="u1", items=("p1", "p2"))

    result = await handle_place_order(cmd=cmd, repo=repo, event_bus=bus)

    assert isinstance(result, OrderDTO)
    assert result.user_id == "u1"
    assert len(repo.saved) == 1
    assert len(bus.emitted) == 1
    assert bus.emitted[0].user_id == "u1"
