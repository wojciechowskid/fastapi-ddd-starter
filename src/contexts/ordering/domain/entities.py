from dataclasses import dataclass, field
from datetime import datetime

from src.contexts.ordering.domain.value_objects import OrderId, OrderItem


@dataclass(frozen=True)
class DraftOrder:
    id: OrderId
    user_id: str
    items: tuple[OrderItem, ...]


@dataclass(frozen=True)
class PlacedOrder:
    id: OrderId
    user_id: str
    items: tuple[OrderItem, ...]
    placed_at: datetime


@dataclass(frozen=True)
class CancelledOrder:
    id: OrderId
    user_id: str
    items: tuple[OrderItem, ...]
    placed_at: datetime
    cancelled_at: datetime
    reason: str


# State union — the type that repos and services work with
Order = DraftOrder | PlacedOrder | CancelledOrder
