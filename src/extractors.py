from __future__ import annotations

import pathlib


def extract_text_from_txt(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def extract_text_from_pdf(path: pathlib.Path) -> tuple[str, str]:
    try:
        import pdfplumber  # type: ignore
    except ImportError:
        return "", "pdfplumber_missing"

    text_parts: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text_parts.append(page.extract_text() or "")

    joined = "\n".join(text_parts).strip()
    if joined:
        return joined, "pdfplumber"
    return "", "pdf_empty"


def extract_text_with_ocr(path: pathlib.Path) -> tuple[str, str]:
    try:
        import fitz  # type: ignore
        import pytesseract  # type: ignore
        from PIL import Image  # type: ignore
    except ImportError:
        return "", "ocr_deps_missing"

    ocr_parts: list[str] = []
    with fitz.open(path) as doc:
        for page in doc:
            pix = page.get_pixmap()
            image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            ocr_parts.append(pytesseract.image_to_string(image))

    return "\n".join(ocr_parts).strip(), "ocr_tesseract"


def detect_document_type(text: str) -> str:
    lowered = text.lower()
    if "invoice" in lowered or "subtotal" in lowered:
        return "invoice"
    if "statement" in lowered or "ending balance" in lowered:
        return "bank_statement"
    return "unknown"
