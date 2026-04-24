# Stack

## Application

- **Python 3.12+**
- **FastAPI** — web framework, automatic OpenAPI docs
- **Pydantic v2** — ports/infrastructure only, never in domain
- **SQLAlchemy 2.x async** — mapped_column, Mapped[], async session
- **PostgreSQL 16+** — partial indexes, JSONB, CTEs where beneficial
- **Alembic** — database migrations
- **RabbitMQ via aio-pika** — async messaging (when needed)
- **httpx** — async HTTP client for external adapters

## Development

- **uv** — dependency management
- **ruff** — linting and formatting
- **mypy** — strict mode type checking
- **import-linter** — enforce architectural boundaries (see ARCHITECTURE.md dependency rules)

## Testing

- **pytest** + **pytest-asyncio** (mode=auto)
- **factory_boy** — complex domain object factories
- **structlog** — logging (no print())

## Infrastructure (when needed)

- **Redis** — caching, distributed locking
- **Kafka / RabbitMQ** — event streaming between services
- **ClickHouse** — analytical queries
