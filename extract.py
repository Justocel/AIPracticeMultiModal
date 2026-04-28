from __future__ import annotations

import argparse
import json
import pathlib

from src.pipeline import run_extraction


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract financial fields from an unstructured file.")
    parser.add_argument("--input", required=True, help="Path to .pdf or .txt document")
    parser.add_argument("--output", help="Optional JSON output path")
    args = parser.parse_args()

    path = pathlib.Path(args.input)
    report = run_extraction(path)
    payload = report.model_dump(mode="json")
    serialized = json.dumps(payload, indent=2, ensure_ascii=True)

    if args.output:
        pathlib.Path(args.output).write_text(serialized, encoding="utf-8")
    else:
        print(serialized)


if __name__ == "__main__":
    main()
