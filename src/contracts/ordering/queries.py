from dataclasses import dataclass


@dataclass(frozen=True)
class GetOrderQuery:
    order_id: str


@dataclass(frozen=True)
class ListUserOrdersQuery:
    user_id: str
