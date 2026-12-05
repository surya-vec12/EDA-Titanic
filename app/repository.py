"""
Data-access layer.

Every function that needs availability or overdue status COMPUTES it from
the loan rows.  Nothing is ever written into an is_available or is_overdue
column.
"""

from typing import List, Optional, Tuple
import sqlite3

LOAN_PERIOD_DAYS = 7


# ---------------------------------------------------------------------------
# Books
# ---------------------------------------------------------------------------

def list_books(
    conn: sqlite3.Connection, search: Optional[str] = None
) -> List[dict]:
    """
    Return every book with derived availability.

    available = copies - COUNT(active loans)
    An active loan is one where returned = 0.
    """
    if search:
        rows = conn.execute(
            """
            SELECT
                b.id,
                b.title,
                b.copies,
                b.copies - COUNT(CASE WHEN l.returned = 0 THEN 1 END) AS available,
                COUNT(CASE WHEN l.returned = 0 THEN 1 END) AS on_loan
            FROM books b
            LEFT JOIN loans l ON l.book_id = b.id
            WHERE b.title LIKE ? OR b.id LIKE ?
            GROUP BY b.id, b.title, b.copies
            ORDER BY b.id
            """,
            (f"%{search}%", f"%{search}%"),
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT
                b.id,
                b.title,
                b.copies,
                b.copies - COUNT(CASE WHEN l.returned = 0 THEN 1 END) AS available,
                COUNT(CASE WHEN l.returned = 0 THEN 1 END) AS on_loan
            FROM books b
            LEFT JOIN loans l ON l.book_id = b.id
            GROUP BY b.id, b.title, b.copies
            ORDER BY b.id
            """
        ).fetchall()
    return [dict(r) for r in rows]


def get_book(conn: sqlite3.Connection, book_id: str) -> Optional[dict]:
    """Single book with derived availability, or None if missing."""
    row = conn.execute(
        """
        SELECT
            b.id,
            b.title,
            b.copies,
            b.copies - COUNT(CASE WHEN l.returned = 0 THEN 1 END) AS available,
            COUNT(CASE WHEN l.returned = 0 THEN 1 END) AS on_loan
        FROM books b
        LEFT JOIN loans l ON l.book_id = b.id
        WHERE b.id = ?
        GROUP BY b.id, b.title, b.copies
        """,
        (book_id,),
    ).fetchone()
    return dict(row) if row else None


# ---------------------------------------------------------------------------
# Loans
# ---------------------------------------------------------------------------

def create_loan(
    conn: sqlite3.Connection,
    book_id: str,
    borrower_alias: str,
    checkout_day: int,
) -> dict:
    """
    Insert a new loan.  Caller must already have verified that a copy is free.
    due_day is always checkout_day + LOAN_PERIOD_DAYS.
    """
    due_day = checkout_day + LOAN_PERIOD_DAYS
    cur = conn.execute(
        """
        INSERT INTO loans (book_id, borrower_alias, checkout_day, due_day, returned)
        VALUES (?, ?, ?, ?, 0)
        """,
        (book_id, borrower_alias, checkout_day, due_day),
    )
    loan_id = cur.lastrowid
    return get_loan(conn, loan_id)


def get_loan(conn: sqlite3.Connection, loan_id: int) -> Optional[dict]:
    """Return a single loan joined with book title."""
    row = conn.execute(
        """
        SELECT
            l.id,
            l.book_id,
            b.title AS book_title,
            l.borrower_alias,
            l.checkout_day,
            l.due_day,
            l.returned
        FROM loans l
        JOIN books b ON b.id = l.book_id
        WHERE l.id = ?
        """,
        (loan_id,),
    ).fetchone()
    if not row:
        return None
    d = dict(row)
    d["returned"] = bool(d["returned"])
    return d


def return_loan(conn: sqlite3.Connection, loan_id: int) -> Tuple[bool, str, Optional[dict]]:
    """
    Mark a loan as returned.

    Returns (success, message, loan_dict_or_None).
    Refuses a second return so availability stays correct.
    """
    loan = get_loan(conn, loan_id)
    if loan is None:
        return False, f"Loan {loan_id} not found", None
    if loan["returned"]:
        return False, f"Loan {loan_id} has already been returned", loan

    conn.execute("UPDATE loans SET returned = 1 WHERE id = ?", (loan_id,))
    loan = get_loan(conn, loan_id)
    return True, "Loan returned successfully", loan


def list_overdue(
    conn: sqlite3.Connection, current_day: int
) -> List[dict]:
    """
    Overdue rule (computed on every read, never stored):

        current_day > due_day  AND  returned = 0

    Due day itself is NOT overdue.
    """
    rows = conn.execute(
        """
        SELECT
            l.id AS loan_id,
            l.book_id,
            b.title AS book_title,
            l.borrower_alias,
            l.checkout_day,
            l.due_day,
            (? - l.due_day) AS days_overdue
        FROM loans l
        JOIN books b ON b.id = l.book_id
        WHERE l.returned = 0
          AND ? > l.due_day
        ORDER BY l.due_day, l.id
        """,
        (current_day, current_day),
    ).fetchall()
    return [dict(r) for r in rows]


def count_active_loans_for_book(conn: sqlite3.Connection, book_id: str) -> int:
    """How many copies of this title are currently out."""
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM loans WHERE book_id = ? AND returned = 0",
        (book_id,),
    ).fetchone()
    return row["n"]
