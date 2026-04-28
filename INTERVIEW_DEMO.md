# Demo script (5-7 min)

## 1) Problem framing (45s)
- Goal: extract structured financial data from unstructured docs (invoices + bank statements).
- Constraint: support mixed quality inputs (machine-readable PDF, scanned PDF, plain text exports).
- Approach: hybrid system = parser/OCR + LLM structured extraction + deterministic validation rules.

## 2) Architecture walkthrough (60-90s)
- Ingestion: `extract.py` receives a `.pdf` or `.txt`.
- Parsing:
  - native text route for digital docs.
  - OCR route when native extraction is empty.
- Extraction:
  - primary: LLM structured JSON (if `OPENAI_API_KEY` is set).
  - fallback: deterministic regex extraction.
- Validation:
  - invoice: `subtotal + taxes ~= total`.
  - bank statement: require `ending_balance`.

## 3) Live run (2 min)
```bash
python extract.py --input data/samples/invoice_01.txt
python extract.py --input data/samples/statement_01.txt
```

Call out in output:
- `document_type`
- key amounts (`total` / `ending_balance`)
- `source_span`, `confidence`, `validation_errors`

## 4) Evaluation snapshot (1 min)
```bash
python evaluate.py
```

Discuss:
- field-level accuracy on 10 sample docs.
- top mismatch classes and mitigation plan.

## 5) Production-minded trade-offs (1-2 min)
- Why not regex only: brittle with layout changes and OCR artifacts.
- Why not LLM only: need deterministic checks for financial reliability.
- Scaling plan:
  - richer schema per document family
  - confidence thresholds + human review queue
  - cost controls via section-aware chunking and caching.

## 6) Expected interview questions
- Hallucination control:
  - strict schema, low temperature, evidence snippets, post-validation.
- Quality measurement:
  - exact match on critical fields, auto-approve rate, manual review rate.
- Failure strategy:
  - fallback parser, confidence gating, exception telemetry.
