from config.database import async_session_factory
from config.buses import get_event_bus
from contracts.ordering.commands import PlaceOrderCommand, CancelOrderCommand
from contracts.ordering.dto import OrderDTO
from contexts.ordering.application.services import handle_place_order, handle_cancel_order
from contexts.ordering.infrastructure.repositories import SqlAlchemyOrderRepository


async def _handle_place_order(cmd: PlaceOrderCommand) -> OrderDTO:
    """Bus entry point. Resolves dependencies and calls application service."""
    async with async_session_factory() as session:
        repo = SqlAlchemyOrderRepository(session)
        return await handle_place_order(
            cmd=cmd,
            repo=repo,
            event_bus=get_event_bus(),
        )


async def _handle_cancel_order(cmd: CancelOrderCommand) -> OrderDTO:
    async with async_session_factory() as session:
        repo = SqlAlchemyOrderRepository(session)
        return await handle_cancel_order(
            cmd=cmd,
            repo=repo,
            event_bus=get_event_bus(),
        )


COMMAND_HANDLERS = {
    PlaceOrderCommand: _handle_place_order,
    CancelOrderCommand: _handle_cancel_order,
}
