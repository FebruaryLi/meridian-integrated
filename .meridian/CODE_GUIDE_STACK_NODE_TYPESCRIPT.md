<CODE_GUIDE_STACK_NODE_TYPESCRIPT>
# Stack Guide - Node.js/TypeScript

> Supplements CODE_GUIDE.md for Node.js + TypeScript backends.

## Architecture
- Prefer ESM with `"type": "module"`.
- Group by domain with clear application/infra separation.
- Export via index barrels; avoid deep cross-domain imports.

## TypeScript
- Enable `strict` mode with all strict flags.
- Enable additional safety: `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`.
- Treat warnings as errors in CI.

## Logging & Observability
- Use structured JSON logging (e.g., pino) with level, timestamp, requestId.
- Expose `/health` and `/ready` endpoints.
- Attach correlation IDs to requests and propagate to downstream calls.

## HTTP & API
- Map domain errors to precise HTTP status codes.
- Set security headers (e.g., via Helmet); configure CORS explicitly.
- Set timeouts on server and outbound requests; use AbortController.

## Authentication & Authorization
- Prefer session cookies (httpOnly, SameSite, Secure). If using JWTs, keep them short-lived.
- Enforce authorization in handlers and near data access.
- For multi-tenant systems, enforce tenant scoping server-side.

## Database
- Use an ORM or query builder with generated types (e.g., Prisma, Drizzle).
- Version and review migrations; back up before destructive changes.
- Index lookup and join columns; monitor slow queries.
- Wrap multi-step writes in transactions.

## Background Work
- Use a queue (e.g., BullMQ, SQS, Redis) for async jobs; define retry and DLQ behavior.
- Keep scheduled jobs idempotent; guard against duplicate runs.

## Webhooks
- Verify signatures and timestamps.
- Retry with backoff; deduplicate deliveries.
- Log all webhook deliveries for debugging.

## Build & Deploy
- Use a fast bundler (e.g., tsup, esbuild); emit ESM.
- Run typecheck, lint, tests, and build in CI; block merges on failures.
- Use multi-stage Dockerfiles; minimize image size.
</CODE_GUIDE_STACK_NODE_TYPESCRIPT>
