from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class OrderDTO:
    order_id: str
    user_id: str
    items: tuple[str, ...]
    status: str
    created_at: datetime
