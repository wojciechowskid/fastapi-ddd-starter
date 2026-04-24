# Architecture

## Overview

Context-first DDD monolith designed for low coupling and high cohesion.
Each bounded context is fully independent and extractable to a microservice
with zero changes to other contexts.

Cross-context communication happens exclusively through contracts and buses.
No context ever imports another context's internals.

## Directory Structure

```
src/
├── contracts/                         # PUBLIC API between contexts.
│   │                                  #   Frozen dataclasses only. No logic.
│   │                                  #   Every context depends DOWN on this,
│   │                                  #   never SIDEWAYS on another context.
│   └── <context_name>/
│       ├── __init__.py
│       ├── commands.py                # Write intents (frozen dataclasses)
│       ├── queries.py                 # Read intents (frozen dataclasses)
│       ├── events.py                  # Facts that happened (frozen dataclasses)
│       └── dto.py                     # Response/transfer types (frozen dataclasses)
│
├── contexts/
│   └── <context_name>/
│       ├── __init__.py
│       ├── domain/
│       │   ├── __init__.py
│       │   ├── entities.py            # Frozen dataclasses. Internal to context.
│       │   ├── aggregates.py          # Frozen dataclasses. Consistency boundaries.
│       │   │                          #   Only when multiple entities must be
│       │   │                          #   validated/modified together. Not every
│       │   │                          #   context needs aggregates.
│       │   ├── value_objects.py       # Frozen dataclasses. Equality by value.
│       │   ├── services.py            # Pure functions on domain data.
│       │   │                          #   State transitions: f(StateA, ...) -> StateB.
│       │   ├── repositories.py        # ABCs. Per-aggregate (not per-table).
│       │   │                          #   One repo may reconstruct an aggregate
│       │   │                          #   from multiple tables.
│       │   ├── errors.py              # Per-context exception hierarchy.
│       │   │                          #   Inherits from shared DomainError.
│       │   └── types.py              # State unions (DraftOrder | SubmittedOrder),
│       │                              #   NewType wrappers, Literal unions.
│       │
│       ├── application/
│       │   ├── __init__.py
│       │   ├── services.py            # Orchestration functions. Receive ALL
│       │   │                          #   dependencies as arguments (repos, buses).
│       │   │                          #   Never import from config/ or infrastructure/.
│       │   │                          #   Pattern: load → domain fn → persist → emit.
│       │   └── dto.py                 # Internal transfer objects. Plain dataclasses.
│       │                              #   Not Pydantic. For within-context use only.
│       │
│       ├── infrastructure/
│       │   ├── __init__.py
│       │   ├── orm_models.py          # SQLAlchemy 2.x mapped models.
│       │   │                          #   to_domain() / from_domain() methods.
│       │   │                          #   Separate from domain entities.
│       │   ├── repositories.py        # Concrete repo implementations.
│       │   │                          #   Accept AsyncSession via constructor.
│       │   │                          #   Per-aggregate, may touch multiple tables.
│       │   └── adapters/              # External services only.
│       │       ├── __init__.py
│       │       └── <service_name>.py  # stripe.py, claude_api.py, etc.
│       │                              #   Typed wrappers for third-party APIs.
│       │
│       ├── ports/
│       │   ├── __init__.py
│       │   ├── http/
│       │   │   ├── __init__.py
│       │   │   ├── router.py          # FastAPI handlers. Thin: deserialize →
│       │   │   │                      #   resolve deps → call application service →
│       │   │   │                      #   serialize response.
│       │   │   ├── schemas.py         # Pydantic v2 request/response models.
│       │   │   └── deps.py            # Depends() wiring for this context.
│       │   ├── bus/
│       │   │   ├── __init__.py
│       │   │   ├── command_handlers.py  # Handlers + COMMAND_HANDLERS dict.
│       │   │   ├── query_handlers.py    # Handlers + QUERY_HANDLERS dict.
│       │   │   └── event_handlers.py    # Handlers + EVENT_HANDLERS dict.
│       │   ├── tasks.py               # Background/scheduled tasks. When needed.
│       │   └── urls.py                # Route registry. Wires router to paths.
│       │
│       └── tests/
│           ├── __init__.py
│           ├── domain/
│           ├── application/
│           └── infrastructure/
│
├── shared/
│   ├── __init__.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── errors.py                  # DomainError base exception.
│   │   ├── types.py                   # Shared ID types (UUID-backed NewTypes).
│   │   └── interfaces.py             # Protocol classes for buses and repos.
│   │                                  #   EventBus, QueryBus, CommandBus protocols.
│   │                                  #   Application services type-hint against these.
│   └── infrastructure/
│       ├── __init__.py
│       ├── command_bus.py             # Concrete CommandBus (implements Protocol).
│       ├── query_bus.py               # Concrete QueryBus (implements Protocol).
│       └── event_bus.py               # Concrete EventBus (implements Protocol).
│
├── config/
│   ├── __init__.py
│   ├── settings.py                    # Pydantic Settings. Env-based configuration.
│   ├── database.py                    # Configured async engine, sessionmaker,
│   │                                  #   get_session dependency provider.
│   ├── buses.py                       # Bus instances + handler registration.
│   │                                  #   Imports handler dicts from each context,
│   │                                  #   registers them with bus instances.
│   │                                  #   Exposes get_command_bus(), get_query_bus(),
│   │                                  #   get_event_bus() dependency providers.
│   └── app.py                         # FastAPI app factory. Mounts context routers,
│                                      #   sets up middleware, lifespan.
│
└── main.py                            # Entry point: from config.app import app
```

## Dependency Rules

Enforceable with `import-linter`.

```
contexts/<any>/domain/         →  shared/domain/              ✓
contexts/<any>/domain/         →  everything else              ✗

contexts/<any>/application/    →  own domain/                  ✓
contexts/<any>/application/    →  contracts/<any>/             ✓  (bus calls)
contexts/<any>/application/    →  shared/domain/               ✓  (interfaces only)
contexts/<any>/application/    →  config/                      ✗  NEVER
contexts/<any>/application/    →  own infrastructure/          ✗  NEVER
contexts/<any>/application/    →  shared/infrastructure/       ✗  NEVER

contexts/<any>/infrastructure/ →  own domain/                  ✓
contexts/<any>/infrastructure/ →  shared/                      ✓

contexts/<any>/ports/          →  own application/             ✓
contexts/<any>/ports/          →  contracts/<any>/             ✓
contexts/<any>/ports/          →  config/                      ✓  (dependency providers)
contexts/<any>/ports/          →  shared/domain/               ✓

contexts/<any>/                →  contexts/<other>/            ✗  NEVER

contracts/                     →  shared/domain/               ✓  (base types only)
contracts/                     →  contexts/                    ✗  NEVER

config/                        →  shared/                      ✓
config/                        →  contexts/*/ports/            ✓  (handler registration)
```

## Cross-Context Communication

### Event (something happened, others react)
```
ordering/application/services.py
  → calls event_bus.emit(OrderPlaced(...))

shipping/ports/bus/event_handlers.py
  → registered handler reacts to OrderPlaced
  → resolves dependencies, calls shipping application service
```

### Query (need data from another context)
```
ordering/application/services.py
  → calls query_bus.handle(GetUserQuery(user_id=x))
  → receives UserDTO from contracts/identity/dto.py

identity/ports/bus/query_handlers.py
  → registered handler processes GetUserQuery
  → resolves dependencies, calls identity application service
  → returns UserDTO
```

### Command (tell another context to do something)
```
shipping/application/services.py
  → calls command_bus.handle(ChargePaymentCommand(...))

billing/ports/bus/command_handlers.py
  → registered handler processes ChargePaymentCommand
  → resolves dependencies, calls billing application service
```

### External service (third-party API)
```
ordering/application/services.py
  → receives stripe_adapter as argument (injected by port)
  → calls stripe_adapter.charge(amount)

ordering/infrastructure/adapters/stripe.py
  → implements the adapter, wraps httpx calls
```

## Microservice Extraction Test

To extract a context (e.g., identity) into a separate service:

1. Move `contexts/identity/` to new service.
2. Move `contracts/identity/` to a shared package (or keep in both repos).
3. In the monolith: replace identity's bus handler registrations in
   `config/buses.py` with handlers that forward over HTTP/gRPC.
4. Every other context: **zero code changes**. They still call
   `query_bus.handle(GetUserQuery(...))` — only the handler changed.
