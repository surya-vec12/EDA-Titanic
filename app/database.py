"""
SQLite database connection and helpers.

All state that can be calculated (availability, overdue) is derived on read.
We never store is_available or is_overdue columns.
"""

import sqlite3
from pathlib import Path
from contextlib import contextmanager

# Database lives next to the project root so seed and app share the same file
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "library.db"


def get_connection() -> sqlite3.Connection:
    """Return a connection with row factory enabled for dict-like access."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def get_db():
    """Context manager that yields a connection and always closes it."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_schema(conn: sqlite3.Connection) -> None:
    """
    Create the two tables.  Availability and overdue are intentionally
    absent — they are calculated from loans at query time.
    """
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS books (
            id      TEXT PRIMARY KEY,
            title   TEXT NOT NULL,
            copies  INTEGER NOT NULL CHECK (copies > 0)
        );

        CREATE TABLE IF NOT EXISTS loans (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id         TEXT NOT NULL,
            borrower_alias  TEXT NOT NULL,
            checkout_day    INTEGER NOT NULL,
            due_day         INTEGER NOT NULL,
            returned        INTEGER NOT NULL DEFAULT 0 CHECK (returned IN (0, 1)),
            FOREIGN KEY (book_id) REFERENCES books(id)
        );

        CREATE INDEX IF NOT EXISTS idx_loans_book_id ON loans(book_id);
        CREATE INDEX IF NOT EXISTS idx_loans_returned ON loans(returned);
        """
    )
