# ADR 0003: Time via port and Instant parameter

## Status
Accepted

## Context
Events carry timestamps. Calling `Instant.now()` inside the domain makes tests non-deterministic and hides a dependency on the system clock.

## Decision
Aggregate methods receive `Instant now` as a parameter. The application layer obtains it from `TimePort`. Tests use `FixedTime`.

## Consequences
- Domain behaviour is fully deterministic.
- Callers must pass the time explicitly; this is a small cost for testability.
