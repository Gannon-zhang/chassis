# ADR-005: REST/HTTP for Inter-Service Communication

## Status

Accepted

## Context

Microservices need to communicate with each other. We must choose a
communication protocol that balances simplicity, debuggability, and
operational requirements.

## Decision

Services will communicate via synchronous REST/HTTP calls through the
API Gateway.

## Rationale

1. **Simplicity**: REST is the most widely understood protocol. No additional
   infrastructure needed.
2. **Debuggability**: HTTP requests can be inspected with curl, browser dev
   tools, or any HTTP client.
3. **No new infrastructure**: No message broker or gRPC proxy required for
   development.
4. **Gradual evolution**: When async patterns are needed later, the gateway
   can fan out to a message queue without changing the public API.

## Consequences

### Positive

- Easy to develop and debug.
- Rich ecosystem of HTTP tools (middleware, logging, tracing).
- Standard HTTP status codes for error handling.

### Negative

- Synchronous calls introduce latency (each hop adds network round-trip).
- No built-in retry or circuit breaker (must implement manually or use a proxy).
- Tight coupling between services during request processing.

## Migration Path

When event-driven patterns are needed (e.g., document create triggers a
webhook), we can introduce RabbitMQ or Redis Streams behind the gateway
without changing the client-facing API.
