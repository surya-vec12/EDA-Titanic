# Lending Library API

**CareerSwami · Python & Backend Engineering · Project 1**

A local lending API where **availability** and **overdue** status are always *derived* from loan records and never stored.

Three titles, six physical copies, a seven-day loan period counted in project days.

---

## What this service does

| Operation        | Endpoint              | Notes                                      |
|------------------|-----------------------|--------------------------------------------|
| List / search    | `GET /books`          | Availability calculated on every read      |
| Get one book     | `GET /books/{id}`     | 404 if missing                             |
| Borrow           | `POST /loans`         | Refuses when no copies free or book unknown|
| Return           | `POST /returns`       | Refuses a second return                    |
| Overdue report   | `GET /overdue`        | Requires `as_of_day` so the rule is testable|

### The four rules this service must get right

1. **Borrowing the second copy of a one-copy book** → refused with 409 while the first is out.  
2. **"Overdue" is never a stored flag** → computed as `current_day > due_day AND not returned`.  
3. **Returning a loan twice** → second return refused with 409.  
4. **Borrowing a book that does not exist** → 404, nothing written.

---

## Quick start (clean machine)

Tested with **Python 3.11+**.  Pin the exact versions below.

```bash
# 1. Clone / unzip and enter the project
cd lending-api

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Install pinned dependencies
pip install -r requirements.txt

# 4. Seed the three books (creates data/library.db)
python scripts/seed.py

# 5. Start the API
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open the interactive docs: http://127.0.0.1:8000/docs

You should be able to borrow a book within ten minutes of cloning.

---

## Project layout

```
lending-api/
├── README.md                 ← you are here
├── requirements.txt          ← pinned versions
├── app/
│   ├── __init__.py
│   ├── main.py               ← FastAPI routes
│   ├── database.py           ← SQLite connection + schema
│   ├── repository.py         ← all queries; availability & overdue derived here
│   └── schemas.py            ← Pydantic request/response models
├── data/
│   ├── books.csv             ← catalogue source
│   └── library.db            ← created by seed (git-ignored)
├── scripts/
│   └── seed.py               ← creates the three books & six copies
├── docs/
│   ├── domain.md             ← domain diagram + derived values
│   ├── route-plan.md         ← every endpoint before it was written
│   └── evidence-log.csv      ← expected → actual → conclusion
├── examples/
│   └── request-response.md   ← worked curl examples including every refusal
└── templates/                ← filled starter-kit templates
    ├── domain.csv
    ├── route-plan.csv
    └── test-cases.csv
```

---

## Design decisions (documented for the reviewer)

| Decision | Choice | Reason |
|----------|--------|--------|
| Availability | Derived | `copies − active loans`. A stored boolean eventually disagrees with the loans table. |
| Overdue | Derived | Flag would be stale the next day. Endpoint takes `as_of_day` so it is testable. |
| Same alias, multiple copies of one title | Allowed | Brief left it open; we document the decision and only enforce the physical copy limit. |
| Time unit | Project days (integers) | Keeps arithmetic and tests clean. |
| Framework | FastAPI + SQLite | Free, local, automatic validation & OpenAPI docs. |
| Error style | Explicit status + readable message | 500 with empty body is treated as a defect. |

Full domain diagram and route plan live in `docs/`.

---

## How to verify the four rules yourself

After seeding and starting the server, walk through `examples/request-response.md`.  
It contains the exact curl commands and expected status codes for every success and every refusal.

Evidence of those runs is recorded in `docs/evidence-log.csv`.

---

## Optional stretch (not implemented)

- Reservation queue when no copies are free  
- Loan-history endpoint per alias  

Labelled clearly as stretch if you add them later.

---

## Honesty & AI disclosure

- All borrower aliases and data are fictional.  
- No public hosting, no real credentials, no paid services.  
- AI assistance was used to scaffold structure and wording; every query, status code and refusal was checked by running the server and inspecting the database.

---

## Support

If something in the brief or this repository is unclear:

- support@careerswami.com  
- WhatsApp +91 7383138418  

Include the track name and the email you enrolled with.
