# Design Philosophy

## Make Illegal States Unrepresentable (Scott Wlaschin)

Model states as **distinct types**, not flags or strings.

```python
# WRONG: stringly-typed state
@dataclass(frozen=True)
class Order:
    status: str  # "draft", "submitted", "fulfilled"

# RIGHT: distinct types per state
@dataclass(frozen=True)
class DraftOrder:
    id: OrderId
    items: tuple[OrderItem, ...]

@dataclass(frozen=True)
class SubmittedOrder:
    id: OrderId
    items: tuple[OrderItem, ...]
    submitted_at: datetime

@dataclass(frozen=True)
class FulfilledOrder:
    id: OrderId
    items: tuple[OrderItem, ...]
    submitted_at: datetime
    fulfilled_at: datetime

# State union in types.py:
Order = DraftOrder | SubmittedOrder | FulfilledOrder
```

**Constructors are the validation boundary.** Use `@classmethod` factory methods
that enforce invariants. If `__init__` completes, the object is valid.

```python
@dataclass(frozen=True)
class Email:
    value: str

    def __post_init__(self):
        if "@" not in self.value:
            raise ValueError(f"Invalid email: {self.value}")
```

`__post_init__` guards are for **hard invariants** (programmer errors).
User input validation happens at the port boundary (Pydantic schemas).

Represent optionality explicitly: `None` is fine. Avoid stringly-typed sentinels.

## Functional Where Reasonable, OOP Where Needed

### Domain Layer — Functional

- **Data is dumb data.** Frozen dataclasses with no business methods.
  Entities, aggregates, value objects, events — all just data.
- **Logic lives in pure functions.** `services.py` contains functions
  that take domain data in and return new domain data out.
  Signature is the contract: `submit_order(DraftOrder, Inventory) -> SubmittedOrder`.
- **Easy to test.** Call function with frozen input, assert frozen output.
  No mocking, no setup.

### Application Layer — Orchestration Functions

- **Functions by default.** Most application services are just:
  load → call domain function → persist → emit event.
  That's a function, not a class.
- **Classes when DI can't be handled by the framework.** Background workers,
  scheduled tasks — outside FastAPI's request lifecycle.
- **All dependencies as arguments.** Repos, buses, adapters — all passed in.
  Never imported from config or infrastructure.

### Infrastructure & Ports — OOP

- **Repository ABCs** in domain, concrete implementations in infrastructure.
- **Adapters** for external services — classes with typed methods.
- **FastAPI's `Depends()`** is the composition root for HTTP ports.
- **Bus handlers** resolve dependencies from config and pass to application services.

### The No-Hybrid Rule

A given layer is clearly one or the other:
- Domain = frozen data + pure functions.
- Application = orchestration functions receiving injected deps.
- Infrastructure = OOP classes implementing interfaces.
- Ports = thin wiring that resolves deps and calls application functions.

## Domain Exceptions for Expected Failures

Idiomatic Python. No Result types — Python has no exhaustive match enforcement.

```python
# domain/errors.py
class OrderError(DomainError): ...
class InsufficientStock(OrderError):
    def __init__(self, order_id: OrderId, missing: list[ItemId]):
        self.order_id = order_id
        self.missing = missing
        super().__init__(f"Insufficient stock for order {order_id}")

# domain/services.py
def submit_order(draft: DraftOrder, inventory: Inventory) -> SubmittedOrder:
    if not inventory.has_stock(draft.items):
        raise InsufficientStock(draft.id, missing=...)
    return SubmittedOrder(...)

# ports/http/router.py — catches context error base
@router.post(...)
async def submit(cmd: SubmitSchema, service=Depends(...)):
    try:
        result = await service(cmd.to_command())
        return SubmittedResponse.from_dto(result)
    except OrderError as e:
        raise HTTPException(422, detail=str(e))
```

## Pydantic Boundaries

**Pydantic lives in:**
- Ports: request/response schemas (`ports/http/schemas.py`)
- Infrastructure: ORM ↔ external serialization, config
- Anywhere data crosses a **system boundary**

**Pydantic does NOT live in:**
- Domain layer (frozen dataclasses only)
- Application layer DTOs (plain dataclasses)
- Contracts (frozen dataclasses)

**Mapping is always explicit:**
- `schema.to_command() -> Command` at the port boundary
- `orm_model.to_domain() -> Entity` at the infrastructure boundary
- No magic, no auto-mapping

## Bus Protocol Interfaces

Application services type-hint against Protocol classes from `shared/domain/interfaces.py`.
They never import concrete bus implementations.

```python
# shared/domain/interfaces.py
from typing import Protocol, Any

class EventBus(Protocol):
    async def emit(self, event: Any) -> None: ...

class QueryBus(Protocol):
    async def handle(self, query: Any) -> Any: ...

class CommandBus(Protocol):
    async def handle(self, command: Any) -> Any: ...

# application/services.py — depends on Protocol, not implementation
async def place_order(
    cmd: PlaceOrderCommand,
    repo: OrderRepositoryInterface,
    event_bus: EventBus,
    query_bus: QueryBus,
) -> OrderDTO:
    ...
```
