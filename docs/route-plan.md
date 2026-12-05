# Route Plan

Every endpoint was planned before implementation.  
Success and failure cases are listed so the service can be judged against them.

| Method | Path              | Inputs                                      | Success                         | Error cases                                                                 |
|--------|-------------------|---------------------------------------------|---------------------------------|-----------------------------------------------------------------------------|
| GET    | `/`               | —                                           | 200 service info                | —                                                                           |
| GET    | `/books`          | `q` (optional search string)                | 200 list of books + availability| —                                                                           |
| GET    | `/books/{book_id}`| path `book_id`                              | 200 single book                 | **404** unknown book id                                                     |
| POST   | `/loans`          | body: `book_id`, `borrower_alias`, `checkout_day` | 201 Loan created            | **404** book does not exist<br>**409** no copies available<br>**422** missing / invalid fields |
| POST   | `/returns`        | body: `loan_id`                             | 200 Loan marked returned        | **404** loan not found<br>**409** already returned                          |
| GET    | `/overdue`        | query `as_of_day` (required, ≥ 1)           | 200 list of overdue loans       | **422** missing / invalid `as_of_day`                                       |

## Status-code conventions used

| Code | Meaning in this service                                      |
|------|--------------------------------------------------------------|
| 200  | Successful read or return                                    |
| 201  | Loan successfully created                                    |
| 404  | Referenced resource does not exist (book or loan)            |
| 409  | Business-rule conflict (no copies left, already returned)    |
| 422  | Request body / query failed Pydantic validation           |

## Notes on the four critical rules

1. **Borrowing the second copy of a one-copy book** → 409 while the first is out.  
2. **Overdue as a stored flag** → never done; computed from `as_of_day`.  
3. **Returning a loan twice** → second call returns 409.  
4. **Borrowing a book that does not exist** → 404, nothing written.
