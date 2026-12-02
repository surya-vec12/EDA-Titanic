# ADR 0001: Domain module independent of frameworks

## Status
Accepted

## Context
The brief requires the domain to stay independent of Spring, JPA, HTTP and database adapters. Framework annotations in the model would couple business rules to infrastructure and slow down tests.

## Decision
The `domain` module is plain Java 17. Its only dependency is JUnit (test scope). A Maven Enforcer `bannedDependencies` rule fails the build if Spring, Jakarta, JPA or Hibernate is added.

## Consequences
- Domain tests run in milliseconds with no container.
- Persistence mapping must live in a separate adapter module later.
- The enforcer rule makes the boundary checkable, not just a convention.
