from dataclasses import dataclass


@dataclass(frozen=True)
class PlaceOrderCommand:
    user_id: str
    items: tuple[str, ...]


@dataclass(frozen=True)
class CancelOrderCommand:
    order_id: str
    reason: str
