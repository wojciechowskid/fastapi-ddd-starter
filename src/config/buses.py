from shared.infrastructure.command_bus import CommandBus
from shared.infrastructure.query_bus import QueryBus
from shared.infrastructure.event_bus import EventBus

command_bus = CommandBus()
query_bus = QueryBus()
event_bus = EventBus()


def register_all_handlers() -> None:
    """Import handler dicts from each context and register with buses.

    Called once at startup from app.py lifespan.
    Add new contexts here as they are created.
    """
    # Example (uncomment when contexts exist):
    #
    # from contexts.ordering.ports.bus.command_handlers import COMMAND_HANDLERS as ordering_commands
    # from contexts.ordering.ports.bus.event_handlers import EVENT_HANDLERS as ordering_events
    # from contexts.identity.ports.bus.query_handlers import QUERY_HANDLERS as identity_queries
    #
    # for cmd, handler in ordering_commands.items():
    #     command_bus.register(cmd, handler)
    #
    # for query, handler in identity_queries.items():
    #     query_bus.register(query, handler)
    #
    # for event, handlers in ordering_events.items():
    #     for h in handlers:
    #         event_bus.register(event, h)
    pass


def get_command_bus() -> CommandBus:
    return command_bus


def get_query_bus() -> QueryBus:
    return query_bus


def get_event_bus() -> EventBus:
    return event_bus
