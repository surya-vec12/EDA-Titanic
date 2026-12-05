# Domain Diagram

## Entities

```
┌─────────────────────┐         ┌──────────────────────────────────────┐
│       books         │         │                loans                 │
├─────────────────────┤         ├──────────────────────────────────────┤
│ id        TEXT  PK  │◄────────│ book_id         TEXT  FK             │
│ title     TEXT      │  1    * │ id              INTEGER PK           │
│ copies    INTEGER   │         │ borrower_alias  TEXT                 │
└─────────────────────┘         │ checkout_day    INTEGER              │
                                │ due_day         INTEGER              │
                                │ returned        INTEGER (0|1)        │
                                └──────────────────────────────────────┘
```

## Derived values (never stored)

| Value        | Formula / rule                                      | Where computed          |
|--------------|-----------------------------------------------------|-------------------------|
| `available`  | `books.copies − COUNT(loans WHERE returned = 0)`    | Every book read         |
| `on_loan`    | `COUNT(loans WHERE returned = 0)`                   | Every book read         |
| `is_overdue` | `current_day > due_day AND returned = 0`            | Overdue report endpoint |
| `due_day`    | `checkout_day + 7` (loan period is fixed)           | Written once at borrow  |

## Design decisions

1. **Availability is derived.**  
   Storing a boolean `available` would eventually disagree with the loans table.  
   We calculate it on every read from the active-loan count.

2. **Overdue is derived.**  
   A stored `is_overdue` flag is only correct at the moment it is written.  
   The overdue endpoint therefore requires an `as_of_day` query parameter so the rule can be evaluated for any project day (and tested without waiting).

3. **One alias may hold multiple copies of the same title.**  
   The brief left this open.  We allow it.  Documented here and enforced only by the physical copy limit (availability check).

4. **Project days, not calendar dates.**  
   All arithmetic uses integer day numbers.  This keeps tests deterministic and the overdue rule obvious.

5. **No soft deletes.**  
   A returned loan stays in the table with `returned = 1`.  This preserves history and makes double-return detection trivial.
