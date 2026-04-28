from __future__ import annotations

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

from dateutil import parser as date_parser


CURRENCY_BY_SYMBOL = {
    "$": "USD",
    "€": "EUR",
    "£": "GBP",
}


def normalize_whitespace(text: str) -> str:
    return re.sub(r"[ \t]+", " ", text).strip()


def normalize_currency(text: str | None) -> str | None:
    if not text:
        return None
    cleaned = text.strip().upper()
    if cleaned in {"USD", "EUR", "GBP", "ARS", "BRL"}:
        return cleaned
    return CURRENCY_BY_SYMBOL.get(cleaned)


def parse_decimal(value: str | None) -> Decimal | None:
    if not value:
        return None
    raw = value.strip().replace(" ", "")
    raw = re.sub(r"[A-Za-z$€£]", "", raw)

    if "," in raw and "." in raw:
        if raw.rfind(",") > raw.rfind("."):
            raw = raw.replace(".", "").replace(",", ".")
        else:
            raw = raw.replace(",", "")
    elif "," in raw:
        raw = raw.replace(".", "").replace(",", ".")

    try:
        return Decimal(raw)
    except InvalidOperation:
        return None


def parse_date(value: str | None) -> str | None:
    if not value:
        return None
    try:
        dt: datetime = date_parser.parse(value, dayfirst=False, fuzzy=True)
    except (ValueError, TypeError, OverflowError):
        return None
    return dt.date().isoformat()
