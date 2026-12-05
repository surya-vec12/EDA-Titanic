"""
Lending Library API

Availability and overdue status are always derived from loan records.
They are never stored as columns.
"""

from typing import List, Optional
from fastapi import FastAPI, Query, HTTPException, status
from fastapi.responses import JSONResponse

from .database import get_db, init_schema
from . import repository as repo
from .schemas import (
    BorrowRequest,
    ReturnRequest,
    BookOut,
    LoanOut,
    OverdueItem,
    MessageOut,
    ErrorOut,
)

app = FastAPI(
    title="Lending Library API",
    description=(
        "A small lending service where availability and overdue status "
        "are calculated on every read, never stored."
    ),
    version="1.0.0",
)


# ---------------------------------------------------------------------------
# Startup – ensure schema exists (seed is a separate script)
# ---------------------------------------------------------------------------

@app.on_event("startup")
def on_startup():
    with get_db() as conn:
        init_schema(conn)


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------

@app.get("/", tags=["meta"])
def root():
    return {
        "service": "Lending Library API",
        "docs": "/docs",
        "note": "Availability and overdue are derived, never stored.",
    }


# ---------------------------------------------------------------------------
# Books – list / search / get
# ---------------------------------------------------------------------------

@app.get(
    "/books",
    response_model=List[BookOut],
    tags=["books"],
    summary="List or search books with derived availability",
)
def list_books(
    q: Optional[str] = Query(
        None, description="Optional search term matched against title or id"
    )
):
    with get_db() as conn:
        books = repo.list_books(conn, search=q)
    return books


@app.get(
    "/books/{book_id}",
    response_model=BookOut,
    tags=["books"],
    responses={404: {"model": ErrorOut}},
)
def get_book(book_id: str):
    with get_db() as conn:
        book = repo.get_book(conn, book_id)
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book '{book_id}' not found",
        )
    return book


# ---------------------------------------------------------------------------
# Borrow
# ---------------------------------------------------------------------------

@app.post(
    "/loans",
    response_model=LoanOut,
    status_code=status.HTTP_201_CREATED,
    tags=["loans"],
    responses={
        404: {"model": ErrorOut, "description": "Unknown book"},
        409: {"model": ErrorOut, "description": "No copies available"},
        422: {"description": "Validation error (missing/invalid fields)"},
    },
    summary="Borrow a book (creates a loan)",
)
def borrow(body: BorrowRequest):
    with get_db() as conn:
        book = repo.get_book(conn, body.book_id)
        if book is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Book '{body.book_id}' not found",
            )
        if book["available"] < 1:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    f"No copies of '{book['title']}' are currently available "
                    f"(all {book['copies']} on loan)"
                ),
            )
        loan = repo.create_loan(
            conn,
            book_id=body.book_id,
            borrower_alias=body.borrower_alias,
            checkout_day=body.checkout_day,
        )
    return loan


# ---------------------------------------------------------------------------
# Return
# ---------------------------------------------------------------------------

@app.post(
    "/returns",
    response_model=LoanOut,
    tags=["loans"],
    responses={
        404: {"model": ErrorOut, "description": "Loan not found"},
        409: {"model": ErrorOut, "description": "Already returned"},
    },
    summary="Return a loan",
)
def return_loan(body: ReturnRequest):
    with get_db() as conn:
        ok, message, loan = repo.return_loan(conn, body.loan_id)
        if not ok:
            if loan is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail=message
                )
            # already returned
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail=message
            )
    return loan


# ---------------------------------------------------------------------------
# Overdue report – evaluation day is required so the rule is testable
# ---------------------------------------------------------------------------

@app.get(
    "/overdue",
    response_model=List[OverdueItem],
    tags=["reports"],
    summary="List overdue loans as of a given project day",
)
def overdue_report(
    as_of_day: int = Query(
        ...,
        ge=1,
        description=(
            "Project day to evaluate against. "
            "Overdue = as_of_day > due_day AND not returned."
        ),
    )
):
    with get_db() as conn:
        items = repo.list_overdue(conn, current_day=as_of_day)
    return items
