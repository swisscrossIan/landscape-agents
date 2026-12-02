from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum

from pydantic import BaseModel, Field


class Category(StrEnum):
    LEAD = "lead"
    EXISTING_CLIENT = "existing_client"
    VENDOR_INVOICE = "vendor_invoice"
    JOB_APPLICANT = "job_applicant"
    E_TRANSFER = "e_transfer"
    SPAM = "spam"
    OTHER = "other"


class TriageResult(BaseModel):
    """What the triage agent reports about one email."""

    category: Category
    urgent: bool
    confidence: float = Field(ge=0, le=1)
    summary: str
    reason: str


@dataclass(frozen=True)
class TriageDecision:
    """What to do with the email, after the business rules are applied."""

    category: Category
    labels: list[str]
    needs_review: bool
    urgent: bool
    notes: list[str] = field(default_factory=list)
