from typing import Any, Callable, Awaitable


class CommandBus:
    """In-process command bus. Exactly one handler per command type."""

    def __init__(self) -> None:
        self._handlers: dict[type, Callable[..., Awaitable[Any]]] = {}

    def register(self, command_type: type, handler: Callable[..., Awaitable[Any]]) -> None:
        if command_type in self._handlers:
            raise ValueError(f"Handler already registered for {command_type.__name__}")
        self._handlers[command_type] = handler

    async def handle(self, command: Any) -> Any:
        command_type = type(command)
        handler = self._handlers.get(command_type)
        if handler is None:
            raise ValueError(f"No handler registered for {command_type.__name__}")
        return await handler(command)
