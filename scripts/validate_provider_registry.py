#!/usr/bin/env python3
"""Validate the provider/model capability registry against its strict contract."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCHEMA = ROOT / "schemas" / "provider-capability-registry.schema.json"


def validate_registry(registry_path: Path, schema_path: Path = DEFAULT_SCHEMA) -> list[str]:
    try:
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot read registry or schema: {exc}"]

    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(registry), key=lambda item: list(item.absolute_path))
    messages = [
        f"{'/'.join(str(part) for part in error.absolute_path) or '<root>'}: {error.message}"
        for error in errors
    ]
    if not messages:
        provider_ids = [item["provider_id"] for item in registry["providers"]]
        if len(provider_ids) != len(set(provider_ids)):
            messages.append("providers: duplicate provider_id")
        for provider in registry["providers"]:
            model_ids = [item["model_id"] for item in provider["models"]]
            if len(model_ids) != len(set(model_ids)):
                messages.append(f"providers/{provider['provider_id']}/models: duplicate model_id")
    return messages


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registry", type=Path)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    args = parser.parse_args()
    errors = validate_registry(args.registry, args.schema)
    if errors:
        print(json.dumps({"status": "INVALID", "errors": errors}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps({"status": "VALID", "registry": str(args.registry)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
