#!/usr/bin/env python3
"""
Seed the library database with the three catalogue titles.

Run from the project root:

    python scripts/seed.py

This script is idempotent: it drops existing tables and recreates them,
so you always start from a clean known state.
"""

import csv
import sys
from pathlib import Path

# Make the app package importable when run as a script
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.database import get_db, init_schema, DB_PATH  # noqa: E402


BOOKS_CSV = ROOT / "data" / "books.csv"


def seed() -> None:
    # Ensure parent folder exists
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with get_db() as conn:
        # Clean slate so repeated runs are deterministic
        conn.executescript(
            """
            DROP TABLE IF EXISTS loans;
            DROP TABLE IF EXISTS books;
            """
        )
        init_schema(conn)

        with open(BOOKS_CSV, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                conn.execute(
                    "INSERT INTO books (id, title, copies) VALUES (?, ?, ?)",
                    (row["id"], row["title"], int(row["copies"])),
                )

        books = conn.execute("SELECT id, title, copies FROM books ORDER BY id").fetchall()
        print(f"Seeded {len(books)} books into {DB_PATH}:")
        for b in books:
            print(f"  {b['id']}  {b['title']:<20}  copies={b['copies']}")


if __name__ == "__main__":
    seed()
