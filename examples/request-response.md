# Worked Request & Response Examples

All examples assume the database has been seeded and the server is running on `http://127.0.0.1:8000`.

Commands use `curl`.  Equivalent calls work from the interactive docs at `/docs`.

---

## 1. List all books (derived availability)

```http
GET /books
```

```bash
curl -s http://127.0.0.1:8000/books | python -m json.tool
```

**Expected response (200)**

```json
[
  {
    "id": "B1",
    "title": "Python Basics",
    "copies": 2,
    "available": 2,
    "on_loan": 0
  },
  {
    "id": "B2",
    "title": "Design Notes",
    "copies": 1,
    "available": 1,
    "on_loan": 0
  },
  {
    "id": "B3",
    "title": "Data Stories",
    "copies": 3,
    "available": 3,
    "on_loan": 0
  }
]
```

---

## 2. Search books

```bash
curl -s "http://127.0.0.1:8000/books?q=Data" | python -m json.tool
```

**Expected (200)** – only Data Stories is returned.

---

## 3. Borrow a book – success

```bash
curl -s -X POST http://127.0.0.1:8000/loans \
  -H "Content-Type: application/json" \
  -d '{"book_id":"B2","borrower_alias":"finch","checkout_day":3}' \
  | python -m json.tool
```

**Expected (201)**

```json
{
  "id": 1,
  "book_id": "B2",
  "book_title": "Design Notes",
  "borrower_alias": "finch",
  "checkout_day": 3,
  "due_day": 10,
  "returned": false,
  "is_overdue": null
}
```

---

## 4. Rule 1 – Borrowing the second copy of a one-copy book (must be refused)

Design Notes has only 1 copy.  After the loan above, a second borrow must fail.

```bash
curl -s -X POST http://127.0.0.1:8000/loans \
  -H "Content-Type: application/json" \
  -d '{"book_id":"B2","borrower_alias":"sparrow","checkout_day":4}' \
  | python -m json.tool
```

**Expected (409 Conflict)**

```json
{
  "detail": "No copies of 'Design Notes' are currently available (all 1 on loan)"
}
```

Nothing is written to the loans table.

---

## 5. Rule 4 – Borrowing a book that does not exist (must be 404)

```bash
curl -s -X POST http://127.0.0.1:8000/loans \
  -H "Content-Type: application/json" \
  -d '{"book_id":"B99","borrower_alias":"finch","checkout_day":5}' \
  | python -m json.tool
```

**Expected (404)**

```json
{
  "detail": "Book 'B99' not found"
}
```

Nothing is written.

---

## 6. Return a loan – success

```bash
curl -s -X POST http://127.0.0.1:8000/returns \
  -H "Content-Type: application/json" \
  -d '{"loan_id":1}' \
  | python -m json.tool
```

**Expected (200)** – `returned` is now `true`.

---

## 7. Rule 3 – Returning a loan twice (must be refused)

```bash
curl -s -X POST http://127.0.0.1:8000/returns \
  -H "Content-Type: application/json" \
  -d '{"loan_id":1}' \
  | python -m json.tool
```

**Expected (409 Conflict)**

```json
{
  "detail": "Loan 1 has already been returned"
}
```

Availability count remains correct.

---

## 8. Overdue report – Rule 2 (derived, never stored)

First create a fresh loan that will become overdue:

```bash
# Borrow again after the return above
curl -s -X POST http://127.0.0.1:8000/loans \
  -H "Content-Type: application/json" \
  -d '{"book_id":"B2","borrower_alias":"finch","checkout_day":3}'
```

Loan has `due_day = 10`.

**Asked on day 10** (due day itself is NOT overdue)

```bash
curl -s "http://127.0.0.1:8000/overdue?as_of_day=10" | python -m json.tool
```

**Expected (200)** – empty list `[]`

**Asked on day 11**

```bash
curl -s "http://127.0.0.1:8000/overdue?as_of_day=11" | python -m json.tool
```

**Expected (200)**

```json
[
  {
    "loan_id": 2,
    "book_id": "B2",
    "book_title": "Design Notes",
    "borrower_alias": "finch",
    "checkout_day": 3,
    "due_day": 10,
    "days_overdue": 1
  }
]
```

---

## 9. Validation at the edge (422)

Missing required field:

```bash
curl -s -X POST http://127.0.0.1:8000/loans \
  -H "Content-Type: application/json" \
  -d '{"book_id":"B1","checkout_day":1}'
```

**Expected (422)** – Pydantic reports that `borrower_alias` is required.
