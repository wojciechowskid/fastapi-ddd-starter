from typing import Any, Callable, Awaitable


class QueryBus:
    """In-process query bus. Exactly one handler per query type."""

    def __init__(self) -> None:
        self._handlers: dict[type, Callable[..., Awaitable[Any]]] = {}

    def register(self, query_type: type, handler: Callable[..., Awaitable[Any]]) -> None:
        if query_type in self._handlers:
            raise ValueError(f"Handler already registered for {query_type.__name__}")
        self._handlers[query_type] = handler

    async def handle(self, query: Any) -> Any:
        query_type = type(query)
        handler = self._handlers.get(query_type)
        if handler is None:
            raise ValueError(f"No handler registered for {query_type.__name__}")
        return await handler(query)
