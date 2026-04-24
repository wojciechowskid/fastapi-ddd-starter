# Event handlers for events from OTHER contexts that this context reacts to.
#
# Example: if ordering needs to react to PaymentConfirmed from billing:
#
# from contracts.billing.events import PaymentConfirmed
#
# async def _on_payment_confirmed(event: PaymentConfirmed) -> None:
#     async with async_session_factory() as session:
#         repo = SqlAlchemyOrderRepository(session)
#         await handle_payment_confirmed(event, repo=repo, event_bus=get_event_bus())
#
# EVENT_HANDLERS = {
#     PaymentConfirmed: [_on_payment_confirmed],
# }

EVENT_HANDLERS: dict = {}
