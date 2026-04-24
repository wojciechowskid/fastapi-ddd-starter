from typing import Any, Callable, Awaitable


class EventBus:
    """In-process event bus. Zero or more handlers per event type."""

    def __init__(self) -> None:
        self._handlers: dict[type, list[Callable[..., Awaitable[Any]]]] = {}

    def register(self, event_type: type, handler: Callable[..., Awaitable[Any]]) -> None:
        self._handlers.setdefault(event_type, []).append(handler)

    async def emit(self, event: Any) -> None:
        event_type = type(event)
        handlers = self._handlers.get(event_type, [])
        for handler in handlers:
            await handler(event)
