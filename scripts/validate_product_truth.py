#!/usr/bin/env python3
"""Validate a Product Truth Sheet against the repository JSON Schema."""
import argparse
import json
import sys
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("product_truth", type=Path, help="Path to product-truth.json")
    args = parser.parse_args()
    schema = json.loads((ROOT / "schemas/product-truth.schema.json").read_text(encoding="utf-8"))
    data = json.loads(args.product_truth.read_text(encoding="utf-8"))
    errors = sorted(Draft202012Validator(schema).iter_errors(data), key=lambda e: list(e.path))
    if errors:
        for error in errors:
            location = ".".join(str(part) for part in error.path) or "<root>"
            print(f"ERROR {location}: {error.message}", file=sys.stderr)
        return 1
    print(f"VALID: {args.product_truth}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
