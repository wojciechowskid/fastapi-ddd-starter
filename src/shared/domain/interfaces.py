from typing import Any, Protocol


class EventBus(Protocol):
    async def emit(self, event: Any) -> None: ...


class QueryBus(Protocol):
    async def handle(self, query: Any) -> Any: ...


class CommandBus(Protocol):
    async def handle(self, command: Any) -> Any: ...
