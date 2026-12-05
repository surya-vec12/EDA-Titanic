"""
Pydantic request / response models.

Validation happens at the edge (FastAPI + Pydantic) so bad data never
reaches the database layer.
"""

from typing import Optional, List
from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# Request bodies
# ---------------------------------------------------------------------------

class BorrowRequest(BaseModel):
    book_id: str = Field(..., min_length=1, description="Catalogue id, e.g. B1")
    borrower_alias: str = Field(
        ..., min_length=1, max_length=64, description="Fictional alias only"
    )
    checkout_day: int = Field(..., ge=1, description="Project day the loan starts")

    @field_validator("borrower_alias")
    @classmethod
    def alias_must_be_clean(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("borrower_alias cannot be empty or whitespace")
        return v


class ReturnRequest(BaseModel):
    loan_id: int = Field(..., ge=1, description="Id of the loan to return")


# ---------------------------------------------------------------------------
# Response models
# ---------------------------------------------------------------------------

class BookOut(BaseModel):
    id: str
    title: str
    copies: int
    available: int  # DERIVED: copies - active loans
    on_loan: int    # DERIVED: active loans


class LoanOut(BaseModel):
    id: int
    book_id: str
    book_title: str
    borrower_alias: str
    checkout_day: int
    due_day: int
    returned: bool
    is_overdue: Optional[bool] = None  # only populated when an evaluation day is given


class OverdueItem(BaseModel):
    loan_id: int
    book_id: str
    book_title: str
    borrower_alias: str
    checkout_day: int
    due_day: int
    days_overdue: int  # current_day - due_day


class MessageOut(BaseModel):
    detail: str


class ErrorOut(BaseModel):
    detail: str
