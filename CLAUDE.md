# CLAUDE.md

## Commands

- `uv run pytest` — Run all tests
- `uv run pytest tests/unit/` — Unit tests only
- `uv run pytest tests/integration/` — Integration tests (requires DB)
- `uv run pytest -x -q` — Stop on first failure, quiet output
- `uv run ruff check .` — Lint
- `uv run ruff format .` — Format
- `uv run mypy src/` — Type check
- `uv run alembic upgrade head` — Apply migrations
- `uv run alembic revision --autogenerate -m "description"` — New migration
- `uv run uvicorn src.main:app --reload` — Dev server

## Core Principles

- Simplicity First: Make every change as simple as possible.
- No Laziness: Find root causes. No temporary fixes.
- Minimal Impact: Only touch what's necessary.
- Low Coupling, High Cohesion: Every context must be extractable to a microservice with zero changes to other contexts.

## Workflow Orchestration

### 1. Plan Mode Default
- Enter plan mode for ANY non-trivial task (3+ steps).
- If something goes sideways, STOP and re-plan immediately.
- Write detailed specs upfront to reduce ambiguity.

### 2. Subagent Strategy
- Use subagents liberally to keep main context window clean.
- One task per subagent for focused execution.
- For complex problems, throw more compute at it.

### 3. Self-Improvement Loop
- After ANY correction: update tasks/lessons.md.
- Write rules that prevent the same mistake.
- Ruthlessly iterate until mistake rate drops.

### 4. Verification Before Done
- Never mark a task complete without proving it works.
- Ask yourself: "Would a staff engineer approve this?"
- Run tests, check logs, demonstrate correctness.

### 5. Demand Elegance (Balanced)
- Pause and ask "is there a more elegant way?"
- Skip this for simple fixes — don't over-engineer.

### 6. Autonomous Bug Fixing
- When given a bug report: just fix it.
- Zero context switching required from the user.

## Task Management

1. Plan First: Write plan to tasks/todo.md
2. Verify Plan: Check in before starting
3. Track Progress: Mark items complete as you go
4. Explain Changes: High-level summary at each step
5. Document Results: Add review section to todo.md
6. Capture Lessons: Update tasks/lessons.md after corrections

## Reference

- Architecture, directory structure & design philosophy: see docs/ARCHITECTURE.md
- Design decisions & Wlaschin principles: see docs/DESIGN.md
- Per-layer conventions: see docs/CONVENTIONS.md
- Stack details: see docs/STACK.md

## Common Mistakes to Avoid

- Do NOT put business methods on frozen dataclasses — logic in pure functions.
- Do NOT put Pydantic in the domain or application layer.
- Do NOT mix ORM models with domain entities — explicit mapping only.
- Do NOT use `session.commit()` — use `async with session.begin():`.
- Do NOT put business logic in ports — ports are thin adapters.
- Do NOT import across bounded contexts — use contracts + buses.
- Do NOT import config/ or infrastructure/ in application services — pass dependencies as arguments.
- Do NOT use `from __future__ import annotations` with Pydantic v2 models.
- Do NOT create `Order(status="pending")` — use distinct types per state.
- Do NOT let `__post_init__` coerce values — reject or pass, never transform.
- Check for data migrations when writing schema migrations.
