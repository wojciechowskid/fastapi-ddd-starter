# Conventions

## Domain Layer

- Frozen dataclasses for all domain types. No business methods on them.
- All logic in pure functions in `services.py`.
  Function signature tells the state transition: `f(StateA, ...) -> StateB`.
- Domain exceptions inherit from per-context base
  (e.g., `class OrderError(DomainError)`).
  Exceptions carry context fields, not just messages.
- No imports from application, infrastructure, ports, or config. Zero.
- Cross-context: never import another context's internals. Use contracts.

## Application Layer

- Functions by default. Classes only when outside FastAPI request lifecycle.
- All dependencies received as arguments: repos, buses, adapters.
  Never import from config/ or infrastructure/.
- Type-hint buses and repos against Protocol/ABC interfaces
  from `shared/domain/interfaces.py` and own `domain/repositories.py`.
- Thin orchestration only: load → call domain function → persist → emit event.
- Let domain exceptions propagate — ports catch them.

## Infrastructure Layer

- ORM models are internal to the context. Never exposed outside infrastructure.
- `to_domain()` / `from_domain()` — explicit mapping, no magic.
  A single repo may touch multiple tables to reconstruct an aggregate.
- `async with session.begin():` for transactions. Never manual commit.
- Repository implementations accept `AsyncSession` via constructor.
- External adapters: typed wrappers for third-party APIs. One file per service.

## Ports Layer

- Pydantic v2 schemas for all HTTP request/response bodies.
- HTTP routers: deserialize → resolve deps via Depends() → call application
  service → serialize response. Catch context exception base → HTTP status.
- Bus handlers: resolve deps from config → call application service → return.
  Export a HANDLERS dict at the bottom of each file for registration.
- `deps.py` per context for Depends() wiring.
- `urls.py` per context for route registry.
- HTTP status codes: 201 creation, 204 deletion, 422 validation, 409 conflict.
- API versioning via path prefix `/api/v1/`.
- All ports are equally thin. Same application service is callable from
  HTTP, bus, background task, or CLI.

## Contracts

- Frozen dataclasses only. No logic, no methods beyond `__post_init__` guards.
- Commands: imperative names (`PlaceOrderCommand`, `ChargePaymentCommand`).
- Queries: question names (`GetUserQuery`, `ListOrdersQuery`).
- Events: past-tense names (`OrderPlaced`, `PaymentCharged`).
- DTOs: noun names (`UserDTO`, `OrderSummaryDTO`).
- Contracts may only import from `shared/domain/` (base types).

## General

- Type hints everywhere, no `Any` (except in bus Protocol signatures).
- Async all the way down — no sync DB calls.
- Imports: stdlib → third-party → local, enforced by ruff (isort).
- Commit messages: imperative mood, <72 chars, reference issue.
- Tests live inside each context: `contexts/<n>/tests/`.
  Mirror the layer structure: `tests/domain/`, `tests/application/`,
  `tests/infrastructure/`.
- Domain function tests: call function with frozen data, assert output.
  No mocking needed.
- Application service tests: pass fake repos and fake buses as arguments.
  No monkeypatching.
- `@pytest.fixture` for setup; factory_boy for complex domain objects.
- No `print()` — structlog only.
