# Domain Analysis: Order

Extracted from `order-domain-requirements.json`.

## Aggregate and entities
| Name | Kind | Notes |
|---|---|---|
| `Order` | Aggregate root / entity | Owns lines, status and events |
| `OrderLine` | Immutable value (record) | productId, unitPrice, quantity |

## Value objects
| Name | Rule |
|---|---|
| `Quantity` | Positive whole number (`int > 0`) |
| `Money` | Non-null, non-negative `BigDecimal` |
| `OrderStatus` | `DRAFT`, `CONFIRMED`, `PAID`, `CANCELLED` |

## Commands
| Command | Method | Pre-condition |
|---|---|---|
| Add line | `Order.addLine` | status is DRAFT |
| Confirm order | `Order.confirm` | status is DRAFT and has at least one line |
| Record payment | `Order.recordPayment` | status is CONFIRMED |
| Cancel order | `Order.cancel` | status is DRAFT or CONFIRMED |

## Events
| Event | Emitted by |
|---|---|
| `OrderConfirmed` | `confirm` |
| `PaymentRecorded` | `recordPayment` |
| `OrderCancelled` | `cancel` |

## Legal transitions
```
DRAFT --confirm--> CONFIRMED --pay--> PAID
DRAFT --cancel--> CANCELLED
CONFIRMED --cancel--> CANCELLED
```

## Illegal transitions (all throw `IllegalTransitionException`)
| Attempt | Reason |
|---|---|
| confirm with zero lines | Brief rule 1 |
| pay a CANCELLED order | Brief rule 3 |
| pay a DRAFT order | Must be confirmed first |
| confirm / add line on a PAID order | Brief rule 4: paid cannot return to draft |
| cancel a PAID order | Design decision, see ADR 0004 |
| cancel a CANCELLED order | Already terminal |

## Invariants
- Quantity is a positive whole number (enforced by `Quantity`).
- Total is derived from immutable line prices and quantities; it is never stored.
- Domain module has no Spring, JPA, HTTP or database dependencies.
