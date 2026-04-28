from __future__ import annotations

import pathlib
import re
import time
from decimal import Decimal

from src.extractors import (
    detect_document_type,
    extract_text_from_pdf,
    extract_text_from_txt,
    extract_text_with_ocr,
)
from src.llm_client import llm_extract_structured
from src.models import ExtractionReport, FinancialExtraction, MonetaryField
from src.normalization import parse_date, parse_decimal


MONEY_PATTERNS = {
    "subtotal": re.compile(r"^\s*(subtotal)\s*[:\-]?\s*([A-Z$€£]{0,3})\s*([0-9][0-9,.\s]+)\s*$", re.I | re.M),
    "taxes": re.compile(r"^\s*(tax|vat|iva)\s*[:\-]?\s*([A-Z$€£]{0,3})\s*([0-9][0-9,.\s]+)\s*$", re.I | re.M),
    "total": re.compile(
        r"^\s*(total amount|total due|total)\s*[:\-]?\s*([A-Z$€£]{0,3})\s*([0-9][0-9,.\s]+)\s*$", re.I | re.M
    ),
    "ending_balance": re.compile(
        r"(ending balance|closing balance)\s*[:\-]?\s*([A-Z$€£]{0,3})\s*([0-9][0-9,.\s]+)", re.I
    ),
}


def _extract_field(pattern: re.Pattern[str], text: str) -> MonetaryField:
    match = pattern.search(text)
    if not match:
        return MonetaryField(confidence=0.0)
    raw_currency = (match.group(2) or "").strip() or None
    raw_amount = match.group(3).strip()
    amount = parse_decimal(raw_amount)
    confidence = 0.85 if amount is not None else 0.2
    return MonetaryField(amount=amount, currency=raw_currency, source_span=match.group(0), confidence=confidence)


def _extract_text_fields(text: str, extraction: FinancialExtraction) -> FinancialExtraction:
    invoice_number = re.search(r"^\s*invoice\s*(?:no|number)?\s*[:#-]?\s*([A-Z0-9-]+)\s*$", text, re.I | re.M)
    vendor = re.search(r"(vendor|from)\s*[:\-]\s*(.+)", text, re.I)
    customer = re.search(r"(customer|bill to)\s*[:\-]\s*(.+)", text, re.I)
    account_holder = re.search(r"(account holder)\s*[:\-]\s*(.+)", text, re.I)
    issue_date = re.search(r"(issue date|invoice date)\s*[:\-]\s*([^\n]+)", text, re.I)
    due_date = re.search(r"(due date)\s*[:\-]\s*([^\n]+)", text, re.I)
    statement_period = re.search(r"(statement period)\s*[:\-]\s*([^\n]+)", text, re.I)

    if invoice_number:
        extraction.invoice_number = invoice_number.group(1).strip()
    if vendor:
        extraction.vendor = vendor.group(2).strip()
    if customer:
        extraction.customer = customer.group(2).strip()
    if account_holder:
        extraction.account_holder = account_holder.group(2).strip()
    if issue_date:
        extraction.issue_date = parse_date(issue_date.group(2))
    if due_date:
        extraction.due_date = parse_date(due_date.group(2))
    if statement_period:
        extraction.statement_period = statement_period.group(2).strip()

    extraction.subtotal = _extract_field(MONEY_PATTERNS["subtotal"], text)
    extraction.taxes = _extract_field(MONEY_PATTERNS["taxes"], text)
    extraction.total = _extract_field(MONEY_PATTERNS["total"], text)
    extraction.ending_balance = _extract_field(MONEY_PATTERNS["ending_balance"], text)
    return extraction


def _validate_financial_consistency(extraction: FinancialExtraction) -> None:
    if extraction.document_type == "invoice":
        subtotal = extraction.subtotal.amount
        taxes = extraction.taxes.amount or Decimal("0")
        total = extraction.total.amount
        if subtotal is not None and total is not None:
            expected = subtotal + taxes
            if abs(expected - total) > Decimal("0.02"):
                extraction.validation_errors.append(
                    f"Total mismatch: expected {expected} from subtotal+taxes but got {total}"
                )
    if extraction.document_type == "bank_statement":
        if extraction.ending_balance.amount is None:
            extraction.validation_errors.append("Missing ending balance in bank statement")


def _get_text(path: pathlib.Path) -> tuple[str, str]:
    if path.suffix.lower() == ".txt":
        return extract_text_from_txt(path), "txt"
    if path.suffix.lower() == ".pdf":
        native_text, parser = extract_text_from_pdf(path)
        if native_text:
            return native_text, parser
        ocr_text, ocr_parser = extract_text_with_ocr(path)
        return ocr_text, ocr_parser
    raise ValueError(f"Unsupported file extension: {path.suffix}")


def run_extraction(path: pathlib.Path) -> ExtractionReport:
    start = time.perf_counter()
    text, parser_used = _get_text(path)
    doc_type = detect_document_type(text)

    llm_result = llm_extract_structured(text)
    if llm_result:
        extraction = llm_result
        extraction.document_type = doc_type if extraction.document_type == "unknown" else extraction.document_type
    else:
        extraction = FinancialExtraction(document_type=doc_type)
        extraction = _extract_text_fields(text, extraction)

    _validate_financial_consistency(extraction)
    elapsed_ms = int((time.perf_counter() - start) * 1000)
    return ExtractionReport(
        input_path=str(path),
        parser_used=parser_used,
        processing_ms=elapsed_ms,
        extraction=extraction,
    )
