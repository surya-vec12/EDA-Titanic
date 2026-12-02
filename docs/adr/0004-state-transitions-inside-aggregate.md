# ADR 0004: State transitions inside the aggregate

## Status
Accepted

## Context
Rules such as "a cancelled order cannot be paid" must hold no matter which caller or adapter touches an order. Putting them in services or controllers risks duplication and bypass.

## Decision
`Order` owns its status and exposes only command methods (`addLine`, `confirm`, `recordPayment`, `cancel`) that validate the current state and throw `IllegalTransitionException` on illegal moves. There is no public status setter. Events are recorded inside the aggregate and pulled by the application layer after saving.

Additional decision not stated in the brief: a PAID order cannot be cancelled, and a CANCELLED order cannot be cancelled again. Refunds and reversals are out of scope.

## Consequences
- Invariants are enforced in one place and covered by unit tests.
- Supporting refunds later would need a new state or command and a new ADR.
