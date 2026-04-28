from __future__ import annotations

import json
import pathlib
from decimal import Decimal

from src.pipeline import run_extraction


def to_decimal_text(value: Decimal | None) -> str | None:
    if value is None:
        return None
    return f"{value:.2f}"


def main() -> None:
    root = pathlib.Path(__file__).parent
    samples_dir = root / "data" / "samples"
    gt_path = root / "data" / "ground_truth.json"
    ground_truth = json.loads(gt_path.read_text(encoding="utf-8"))

    fields = ["document_type", "invoice_number", "account_holder", "total", "ending_balance"]
    correct = {f: 0 for f in fields}
    total = {f: 0 for f in fields}
    mismatches: list[str] = []

    for sample_file in sorted(samples_dir.glob("*.txt")):
        report = run_extraction(sample_file)
        extraction = report.extraction
        expected = ground_truth[sample_file.name]

        predicted = {
            "document_type": extraction.document_type,
            "invoice_number": extraction.invoice_number,
            "account_holder": extraction.account_holder,
            "total": to_decimal_text(extraction.total.amount),
            "ending_balance": to_decimal_text(extraction.ending_balance.amount),
        }

        for field, expected_value in expected.items():
            total[field] += 1
            if predicted.get(field) == expected_value:
                correct[field] += 1
            else:
                mismatches.append(
                    f"{sample_file.name}: {field} expected={expected_value} predicted={predicted.get(field)}"
                )

    print("Field accuracy:")
    for field in fields:
        if total[field] == 0:
            continue
        acc = correct[field] / total[field]
        print(f"- {field}: {correct[field]}/{total[field]} = {acc:.1%}")

    print("\nMismatches:")
    if not mismatches:
        print("- none")
    else:
        for row in mismatches:
            print(f"- {row}")


if __name__ == "__main__":
    main()
