# Order System: Domain Model, Layer Boundaries and ADRs

Java 17 multi-module Maven project modelling an `Order` approval workflow
(DRAFT -> CONFIRMED -> PAID, with CANCELLED) while keeping domain rules independent of frameworks.

## Modules
| Module | Purpose | Depends on |
|---|---|---|
| `domain` | Pure domain model: `Order`, value objects, events | nothing (JUnit for tests) |
| `application` | Use cases (`OrderService`) and ports | `domain` |
| `test-adapters` | In-memory adapters and service tests | `application` |

## Run tests
```bash
mvn clean test
```
Requires JDK 17+ and Maven 3.8+.

## Architecture boundary
`domain/pom.xml` has a Maven Enforcer rule that fails the build if Spring, Jakarta, JPA or Hibernate dependencies are added.

## Docs
- [Domain analysis](docs/domain-analysis.md)
- [ADR 0001: Domain independent of frameworks](docs/adr/0001-domain-independent-of-frameworks.md)
- [ADR 0002: Ports and adapters](docs/adr/0002-ports-and-adapters.md)
- [ADR 0003: Time via port and Instant parameter](docs/adr/0003-time-via-port-and-instant-parameter.md)
- [ADR 0004: State transitions inside aggregate](docs/adr/0004-state-transitions-inside-aggregate.md)
