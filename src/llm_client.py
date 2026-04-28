from __future__ import annotations

import json
import os
from typing import Any

from src.models import FinancialExtraction


SYSTEM_PROMPT = """
You extract financial fields from unstructured documents.
Return only valid JSON matching this schema:
{
  "document_type": "invoice|bank_statement|unknown",
  "vendor": "string|null",
  "customer": "string|null",
  "account_holder": "string|null",
  "invoice_number": "string|null",
  "statement_period": "string|null",
  "issue_date": "YYYY-MM-DD|null",
  "due_date": "YYYY-MM-DD|null",
  "subtotal": {"amount": "number|null", "currency": "string|null", "source_span": "string|null", "confidence": 0-1},
  "taxes": {"amount": "number|null", "currency": "string|null", "source_span": "string|null", "confidence": 0-1},
  "total": {"amount": "number|null", "currency": "string|null", "source_span": "string|null", "confidence": 0-1},
  "ending_balance": {"amount": "number|null", "currency": "string|null", "source_span": "string|null", "confidence": 0-1},
  "validation_errors": []
}
Use null when unknown. Never invent values.
""".strip()


def llm_extract_structured(text: str) -> FinancialExtraction | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    try:
        from openai import OpenAI
    except ImportError:
        return None

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=os.getenv("EXTRACTION_MODEL", "gpt-4.1-mini"),
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text[:20000]},
        ],
        temperature=0,
    )

    content = response.output_text.strip()
    data: dict[str, Any] = json.loads(content)
    return FinancialExtraction.model_validate(data)
