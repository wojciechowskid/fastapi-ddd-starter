from dataclasses import dataclass

from src.shared.domain.types import EntityId


@dataclass(frozen=True)
class OrderId(EntityId):
    pass


@dataclass(frozen=True)
class OrderItem:
    product_id: str
    quantity: int

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError(f"Quantity must be positive, got {self.quantity}")
