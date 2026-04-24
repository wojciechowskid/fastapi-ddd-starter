from fastapi import APIRouter, Depends, HTTPException

from contexts.ordering.application.services import handle_place_order, handle_cancel_order
from contexts.ordering.domain.errors import OrderError
from contexts.ordering.ports.http.deps import get_order_repo, get_ordering_event_bus
from contexts.ordering.ports.http.schemas import (
    PlaceOrderRequest,
    CancelOrderRequest,
    OrderResponse,
)
from shared.domain.interfaces import EventBus
from contexts.ordering.domain.repositories import OrderRepository

router = APIRouter(tags=["ordering"])


@router.post("/orders", response_model=OrderResponse, status_code=201)
async def place_order(
    body: PlaceOrderRequest,
    repo: OrderRepository = Depends(get_order_repo),
    event_bus: EventBus = Depends(get_ordering_event_bus),
) -> OrderResponse:
    try:
        dto = await handle_place_order(
            cmd=body.to_command(),
            repo=repo,
            event_bus=event_bus,
        )
        return OrderResponse(
            order_id=dto.order_id,
            user_id=dto.user_id,
            items=list(dto.items),
            status=dto.status,
            created_at=dto.created_at.isoformat(),
        )
    except OrderError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.post("/orders/{order_id}/cancel", response_model=OrderResponse)
async def cancel_order(
    order_id: str,
    body: CancelOrderRequest,
    repo: OrderRepository = Depends(get_order_repo),
    event_bus: EventBus = Depends(get_ordering_event_bus),
) -> OrderResponse:
    try:
        dto = await handle_cancel_order(
            cmd=body.to_command(order_id),
            repo=repo,
            event_bus=event_bus,
        )
        return OrderResponse(
            order_id=dto.order_id,
            user_id=dto.user_id,
            items=list(dto.items),
            status=dto.status,
            created_at=dto.created_at.isoformat(),
        )
    except OrderError as e:
        raise HTTPException(status_code=422, detail=str(e))
