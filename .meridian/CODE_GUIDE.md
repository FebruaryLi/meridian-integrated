<CODE_GUIDE>
# Code Guide - Universal Baseline

> Stack-specific guidance loads from addons based on `config.yaml` settings.

## Type Safety
- Enable strict type checking; treat type errors as build blockers.
- Use explicit interfaces for API contracts; avoid dynamic/any types.
- Prefer explicit return types over inference for public APIs.

## Project Structure
- Organize by feature/domain (e.g., `billing/`, `users/`) rather than technical layers.
- Use absolute path aliases over deep relative paths.
- Keep boundaries clear: avoid circular dependencies between domains.

## Error Handling
- Use typed errors with stable shape `{ code, message, details }`.
- Don't hide errors with silent fallbacks (e.g., `data || {}`). Fail explicitly so problems surface early.
- Validate all external inputs (HTTP, queues, webhooks, user input) with schemas.
- Map domain errors to precise HTTP status codes.

## Security Essentials
- Load secrets from environment/secret stores; redact in logs.
- Prefer httpOnly cookies for auth tokens; avoid client storage unless tradeoffs are understood.
- Sanitize any third-party HTML before rendering.
- Set security headers; configure CORS explicitly.
- Set timeouts on all outbound requests.

## Testing
- Fast unit tests for pure logic; integration tests at boundaries.
- Use fakes or containers for data stores; mock HTTP at boundaries.
- E2E tests for critical user journeys only.
- Test coverage should focus on changed lines; don't chase 100%.

## Config & Environment
- Validate env vars at startup; fail fast on invalid/missing values.
- Provide example config; never commit real secrets.

---

## API Design (Generic)

- Choose one style (REST, RPC, or GraphQL) and document it.
- Use cursor-based pagination; cap page sizes.
- Prefer UUIDs over sequential IDs for public-facing identifiers.
- Return consistent error responses across all endpoints.

---

## Database (Generic)

- Use typed query builder or ORM with generated types.
- Version and review migrations; back up before destructive changes.
- Index lookup and join columns; monitor slow queries.
- Wrap multi-step writes in transactions.

---

## Background Work (Generic)

- Use message queues for async jobs; define retry and DLQ behavior.
- Keep scheduled jobs idempotent; guard against duplicate runs.

---

## Webhooks (Generic)

- Verify signatures and timestamps.
- Retry with backoff; deduplicate deliveries.

---

## Observability (Generic)

- Use structured logging with level, timestamp, requestId.
- Expose `/health` and `/ready` endpoints.
- Attach correlation IDs to requests; propagate to downstream calls.

---

## Build & Deploy (Generic)

- Run typecheck, lint, tests, and build in CI; block merges on failures.
- Use minimal container images; pin base images.
- Prefer fast bundlers; emit appropriate module format for runtime.
</CODE_GUIDE>
