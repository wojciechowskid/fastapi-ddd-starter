# fastapi-ddd-starter

FastAPI project starter with context-first DDD and microservice-extractable bounded contexts.

## What is this

An opinionated project scaffold for building FastAPI applications where each bounded context is fully independent. You can add features, change existing ones, or extract any context into a separate microservice — without touching other contexts.

The architecture enforces low coupling through three mechanisms: contexts never import each other, all cross-context communication goes through message buses, and architectural boundaries are verified at CI time with `import-linter`.

## Quick Start

```bash
# Clone
git clone https://github.com/wojciechowskid/fastapi-ddd-starter.git
cd fastapi-ddd-starter

# Install dependencies
uv sync --all-extras

# Copy environment template
cp src/config/.env.example src/config/.env

# Run migrations
uv run alembic upgrade head

# Start dev server
uv run uvicorn src.main:app --reload

# Run tests
uv run pytest

# Verify architectural boundaries
uv run lint-imports --config lint-imports.toml
```

## Project Structure

```
src/
├── contracts/                  # Public API between contexts
│   └── <context>/              # Commands, queries, events, DTOs
│                               # (frozen dataclasses only, no logic)
│
├── contexts/                   # Bounded contexts (the core)
│   └── <context>/
│       ├── domain/             # Entities, value objects, pure functions, repo ABCs
│       ├── application/        # Orchestration services (receive all deps as args)
│       ├── infrastructure/     # ORM models, concrete repos, external adapters
│       └── ports/              # HTTP routes, bus handlers, background tasks
│           ├── http/           # FastAPI router, Pydantic schemas, Depends wiring
│           └── bus/            # Command/query/event handlers for bus dispatch
│
├── shared/                     # Reusable building blocks
│   ├── domain/                 # Base errors, ID types, bus Protocol interfaces
│   └── infrastructure/         # Concrete bus implementations
│
├── config/                     # Wiring: settings, database, bus registration, app factory
└── main.py                     # Entry point
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full directory tree with annotations.

## Key Design Decisions

**Context-first, not layer-first.** Each bounded context owns its entire vertical slice: domain, application, infrastructure, and ports. Adding a feature means working inside one directory, not scattering changes across a shared `models/`, `services/`, `views/` tree.

**Contracts as the only interface.** Contexts communicate exclusively through frozen dataclasses defined in `contracts/`. No context ever imports another context's internals. This means any context can be extracted into a separate service by swapping its bus handler registrations — zero changes to other contexts.

**Three buses for three intents.** Command bus (do something, exactly one handler), query bus (get data, exactly one handler), event bus (something happened, zero or more handlers). All in-process, ~50 lines each. When you need a message broker, swap the bus implementation — callers don't change.

**Application services are pure orchestration functions.** They receive all dependencies (repos, buses, adapters) as arguments. They never import from `config/` or `infrastructure/`. This makes them trivially testable: pass a fake repo and a fake bus, assert the result.

**Domain layer is functional.** Frozen dataclasses for all domain objects (entities, value objects, aggregates). All business logic lives in pure functions. State transitions are explicit: `submit_order(DraftOrder) -> SubmittedOrder`. Domain objects have no methods — logic lives in `services.py`.

**Pydantic stays at the boundaries.** Pydantic models exist only in ports (HTTP schemas) and infrastructure (serialization, config). The domain and application layers use plain frozen dataclasses — validated by construction, not by runtime validators.

**Ports are thin adapters.** HTTP routers, bus handlers, and background tasks all do the same thing: receive input, resolve dependencies, call an application service, return output. The same application service is callable from any port.

## Dependency Rules

```
domain/         →  shared/domain/ only. Nothing else.
application/    →  own domain/, contracts/, shared/domain/. Never config/ or infrastructure/.
infrastructure/ →  own domain/, shared/.
ports/          →  own application/, contracts/, config/.
contracts/      →  shared/domain/ only. Never contexts/.
contexts/       →  own internals only. Never another context.
```

Enforced by [import-linter](https://import-linter.readthedocs.io/) via `lint-imports.toml`.

## Adding a New Context

1. Create `contracts/<context>/` with commands, queries, events, DTOs.
2. Create `contexts/<context>/` with domain, application, infrastructure, ports.
3. Register bus handlers in `config/buses.py`.
4. Mount the router in `config/app.py`.

That's it. No other files need to change.

## Testing Strategy

**Domain tests** — call a pure function with frozen input, assert frozen output. No mocking, no setup:

```python
def test_submit_order():
    draft = create_draft(user_id="u1", items=(OrderItem("p1", 1),))
    placed = place_order(draft)
    assert isinstance(placed, PlacedOrder)
```

**Application tests** — pass fake repos and buses as arguments. No monkeypatching:

```python
async def test_handle_place_order():
    repo = FakeOrderRepository()
    bus = FakeEventBus()
    result = await handle_place_order(cmd=cmd, repo=repo, event_bus=bus)
    assert len(bus.emitted) == 1
```

**Infrastructure tests** — integration tests against a real database. Use `pytest` fixtures for session management.

## Example Context

The project includes a complete `ordering` context as a reference implementation showing every layer, every file, and how they connect. Study it, then delete it when you start your own project.

## Claude Code Integration

This project is designed to work with [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview). The `CLAUDE.md` file configures Claude Code's workflow:

- Plan mode for non-trivial tasks
- Task tracking in `tasks/todo.md`
- Self-improvement loop via `tasks/lessons.md`
- Architectural docs in `docs/` for reference during implementation

## Documentation

- [Architecture](docs/ARCHITECTURE.md) — directory structure, dependency rules, communication patterns
- [Design Philosophy](docs/DESIGN.md) — functional domain modeling, Pydantic boundaries, bus protocols
- [Conventions](docs/CONVENTIONS.md) — per-layer coding rules
- [Stack](docs/STACK.md) — technology choices

## Stack

Python 3.12+ · FastAPI · Pydantic v2 · SQLAlchemy 2.x async · PostgreSQL · Alembic · uv · ruff · mypy · pytest · import-linter · structlog

## License

MIT
