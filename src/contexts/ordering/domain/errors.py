from shared.domain.errors import DomainError


class OrderError(DomainError):
    """Base exception for ordering context."""


class OrderNotFound(OrderError):
    def __init__(self, order_id: str) -> None:
        self.order_id = order_id
        super().__init__(f"Order {order_id} not found")


class OrderAlreadyCancelled(OrderError):
    def __init__(self, order_id: str) -> None:
        self.order_id = order_id
        super().__init__(f"Order {order_id} is already cancelled")


class EmptyOrderItems(OrderError):
    def __init__(self) -> None:
        super().__init__("Order must have at least one item")
