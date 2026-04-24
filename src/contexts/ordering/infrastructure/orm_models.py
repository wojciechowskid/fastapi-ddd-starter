import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, func
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from src.contexts.ordering.domain.entities import (
    DraftOrder,
    PlacedOrder,
    CancelledOrder,
    Order,
)
from src.contexts.ordering.domain.value_objects import OrderId, OrderItem


class Base(DeclarativeBase):
    pass


class OrderModel(Base):
    __tablename__ = "orders"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    user_id: Mapped[str] = mapped_column(String, nullable=False)
    items: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    placed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cancel_reason: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    def to_domain(self) -> Order:
        order_id = OrderId(value=self.id)
        items = tuple(OrderItem(product_id=p, quantity=1) for p in self.items)

        if self.status == "CancelledOrder":
            return CancelledOrder(
                id=order_id,
                user_id=self.user_id,
                items=items,
                placed_at=self.placed_at,
                cancelled_at=self.cancelled_at,
                reason=self.cancel_reason or "",
            )
        if self.status == "PlacedOrder":
            return PlacedOrder(
                id=order_id,
                user_id=self.user_id,
                items=items,
                placed_at=self.placed_at,
            )
        return DraftOrder(id=order_id, user_id=self.user_id, items=items)

    @classmethod
    def from_domain(cls, order: Order) -> "OrderModel":
        placed_at = getattr(order, "placed_at", None)
        cancelled_at = getattr(order, "cancelled_at", None)
        cancel_reason = getattr(order, "reason", None)
        return cls(
            id=order.id.value,
            user_id=order.user_id,
            items=[item.product_id for item in order.items],
            status=type(order).__name__,
            placed_at=placed_at,
            cancelled_at=cancelled_at,
            cancel_reason=cancel_reason,
        )
