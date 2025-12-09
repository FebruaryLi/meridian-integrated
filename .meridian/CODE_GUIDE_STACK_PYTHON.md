<CODE_GUIDE_STACK_PYTHON>
# Stack Guide - Python

> Supplements CODE_GUIDE.md for Python backends.

## Type Safety
- Use type hints with mypy or pyright strict mode.
- Use Pydantic or dataclasses for data models.
- Define explicit return types for all public functions.

## Architecture
- Organize by domain (one package per bounded context).
- Use dependency injection (FastAPI Depends, or manual wiring).
- Separate I/O from pure logic for testability.

## HTTP Framework (FastAPI/Flask/Django)
- Use Pydantic models for request/response validation.
- Return typed responses; avoid raw dicts.
- Use middleware for cross-cutting concerns (logging, auth, tracing).

## Error Handling
- Define custom exception hierarchy; don't use generic Exception.
- Map exceptions to HTTP status codes with exception handlers.
- Include correlation IDs in error responses.

## Logging
- Use structlog or python-json-logger for structured output.
- Include request_id, timestamp, level in all logs.
- Redact sensitive data (passwords, tokens, PII).

## Testing
- Use pytest with fixtures for setup/teardown.
- Use httpx.AsyncClient for async endpoint testing.
- Mock external services with responses or pytest-httpx.
- Aim for high coverage on business logic; integration tests at boundaries.

## Dependencies
- Pin dependencies with Poetry, pip-compile, or uv.
- Use virtual environments per project.
- Run pip-audit or safety for vulnerability scanning.

## Async Patterns
- Prefer async/await for I/O-bound operations.
- Use asyncio.TaskGroup for concurrent tasks.
- Set timeouts on all external calls (httpx timeout, asyncio.wait_for).

## Database
- Use SQLAlchemy or async ORMs (e.g., databases, Tortoise).
- Use Alembic for migrations; review before applying.
- Use connection pooling; don't create connections per request.

## Build & Deploy
- Use multi-stage Dockerfiles; minimize image size.
- Run mypy, ruff/black, pytest in CI.
- Use gunicorn/uvicorn with appropriate worker configuration.
</CODE_GUIDE_STACK_PYTHON>
