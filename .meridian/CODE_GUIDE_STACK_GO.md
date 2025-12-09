<CODE_GUIDE_STACK_GO>
# Stack Guide - Go

> Supplements CODE_GUIDE.md for Go backends.

## Type Safety
- Use strict linting (golangci-lint with strict preset).
- Define interfaces at consumer site, not provider.
- Avoid interface{}/any; use generics or concrete types.

## Architecture
- Organize by domain (one package per bounded context).
- Use constructor injection for dependencies.
- Keep main.go thin; wire dependencies explicitly.

## HTTP Framework
- Use chi, echo, gin, or net/http with typed handlers.
- Use middleware for logging, auth, tracing, recovery.
- Define request/response structs; avoid interface{}.

## Error Handling
- Return explicit errors; avoid panic for expected failures.
- Wrap errors with context (fmt.Errorf with %w).
- Use sentinel errors for known failure modes.
- Log errors once at the boundary; don't double-log.

## Logging
- Use zerolog or zap for structured logging.
- Include request_id, timestamp, level in all logs.
- Use log levels appropriately: debug/info/warn/error.

## Testing
- Use table-driven tests for comprehensive coverage.
- Use testify for assertions and mocking.
- Use httptest for HTTP handler testing.
- Mock interfaces at boundaries; avoid mocking the SUT.

## Concurrency
- Use context.Context for cancellation and timeouts.
- Use errgroup for coordinated goroutines.
- Set timeouts on all HTTP clients and database operations.
- Avoid goroutine leaks; always handle cleanup.

## Database
- Use sqlx, pgx, or GORM with typed queries.
- Use migrations (golang-migrate, goose).
- Use connection pooling; configure pool size appropriately.

## Dependencies
- Use Go modules; pin dependencies in go.mod.
- Run go mod tidy before commits.
- Use govulncheck for vulnerability scanning.

## Build & Deploy
- Use multi-stage Dockerfile (scratch or distroless base).
- Run golangci-lint, go test, go vet in CI.
- Cross-compile with GOOS/GOARCH for target platforms.
</CODE_GUIDE_STACK_GO>
