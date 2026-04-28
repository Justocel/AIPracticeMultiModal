from __future__ import annotations

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


DocumentType = Literal["invoice", "bank_statement", "unknown"]


class MonetaryField(BaseModel):
    amount: Decimal | None = None
    currency: str | None = None
    source_span: str | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class FinancialExtraction(BaseModel):
    document_type: DocumentType = "unknown"
    vendor: str | None = None
    customer: str | None = None
    account_holder: str | None = None
    invoice_number: str | None = None
    statement_period: str | None = None
    issue_date: str | None = None
    due_date: str | None = None
    subtotal: MonetaryField = Field(default_factory=MonetaryField)
    taxes: MonetaryField = Field(default_factory=MonetaryField)
    total: MonetaryField = Field(default_factory=MonetaryField)
    ending_balance: MonetaryField = Field(default_factory=MonetaryField)
    validation_errors: list[str] = Field(default_factory=list)


class ExtractionReport(BaseModel):
    input_path: str
    parser_used: str
    processing_ms: int
    extraction: FinancialExtraction
