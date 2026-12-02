# ADR 0002: Ports and adapters

## Status
Accepted

## Context
Use cases need persistence, notifications and time, but the core must not know how they are implemented.

## Decision
The `application` module defines ports: `OrderRepository`, `NotificationPort`, `TimePort`. Implementations are adapters. The `test-adapters` module provides in-memory versions: `InMemoryOrderRepository`, `RecordingNotifier`, `FixedTime`.

## Consequences
- Dependency direction: `test-adapters -> application -> domain`.
- Real adapters (JPA, message broker) can be added without changing domain or use cases.
- Service tests run fast and deterministically.
