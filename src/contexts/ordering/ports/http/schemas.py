from pydantic import BaseModel

from contracts.ordering.commands import PlaceOrderCommand, CancelOrderCommand


class PlaceOrderRequest(BaseModel):
    user_id: str
    items: list[str]

    def to_command(self) -> PlaceOrderCommand:
        return PlaceOrderCommand(user_id=self.user_id, items=tuple(self.items))


class CancelOrderRequest(BaseModel):
    reason: str

    def to_command(self, order_id: str) -> CancelOrderCommand:
        return CancelOrderCommand(order_id=order_id, reason=self.reason)


class OrderResponse(BaseModel):
    order_id: str
    user_id: str
    items: list[str]
    status: str
    created_at: str
