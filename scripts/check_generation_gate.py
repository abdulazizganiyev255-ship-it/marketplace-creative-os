#!/usr/bin/env python3
"""Check whether a frozen gallery plan has both required human approvals."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import stat
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

from append_run_event import DEFAULT_SCHEMA, EventLogError, _read_existing


ROOT = Path(__file__).resolve().parents[1]


class GenerationGateError(ValueError):
    """Raised when approval evidence cannot be trusted."""


def evaluate_generation_gate(
    gallery_plan: Path,
    ledger_path: Path,
    expected_run_id: str,
    schema_path: Path | None = None,
) -> dict[str, Any]:
    try:
        if stat.S_ISLNK(gallery_plan.lstat().st_mode):
            raise GenerationGateError("gallery plan must not be a symbolic link")
        if not stat.S_ISREG(gallery_plan.lstat().st_mode):
            raise GenerationGateError("gallery plan must be a regular file")
        plan_bytes = gallery_plan.read_bytes()
        plan = json.loads(plan_bytes)
    except GenerationGateError:
        raise
    except (OSError, json.JSONDecodeError) as exc:
        raise GenerationGateError(f"cannot read frozen gallery plan: {exc}") from exc
    if not isinstance(plan, dict):
        raise GenerationGateError("gallery plan must be a JSON object")
    if plan.get("run_id") != expected_run_id:
        raise GenerationGateError("gallery plan run_id does not match requested run_id")

    digest = hashlib.sha256(plan_bytes).hexdigest()
    schema_file = schema_path or DEFAULT_SCHEMA
    try:
        schema = json.loads(schema_file.read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        if ledger_path.is_symlink():
            raise GenerationGateError("approval ledger must not be a symbolic link")
        _read_existing(ledger_path, validator, expected_run_id)
        rows = (
            [json.loads(line) for line in ledger_path.read_text(encoding="utf-8").splitlines() if line.strip()]
            if ledger_path.exists() else []
        )
    except (OSError, json.JSONDecodeError, EventLogError, ValueError) as exc:
        raise GenerationGateError(f"approval ledger failed integrity validation: {exc}") from exc

    relevant = [
        row for row in rows
        if row["payload"]["plan_sha256"].lower() == digest
        and row["payload"]["scope"] in {"plan", "paid_generation"}
    ]
    latest: dict[str, dict[str, Any]] = {}
    for row in relevant:
        latest[row["payload"]["scope"]] = row

    reasons = []
    plan_event = latest.get("plan")
    paid_event = latest.get("paid_generation")
    if plan_event is None or plan_event["payload"]["decision"] != "APPROVED":
        reasons.append("the exact gallery plan has no latest APPROVED plan decision")
    if paid_event is None or paid_event["payload"]["decision"] != "APPROVED":
        reasons.append("the exact gallery plan has no latest APPROVED paid_generation decision")
    call_limit = paid_event["payload"].get("authorized_call_limit", 0) if paid_event else 0
    if not isinstance(call_limit, int) or isinstance(call_limit, bool) or call_limit < 1:
        reasons.append("paid_generation approval must authorize at least one provider call")

    spend = paid_event["payload"].get("authorized_spend") if paid_event else None
    currency = paid_event["payload"].get("currency") if paid_event else None
    if spend is not None and (currency is None or spend < 0):
        reasons.append("authorized spend must include a currency and a non-negative amount")

    return {
        "status": "READY_FOR_GENERATION" if not reasons else "BLOCKED",
        "run_id": expected_run_id,
        "gallery_plan_sha256": digest,
        "plan_approval_event_id": plan_event["event_id"] if plan_event else None,
        "paid_generation_approval_event_id": paid_event["event_id"] if paid_event else None,
        "authorized_call_limit": call_limit if not reasons else 0,
        "authorized_spend": spend if not reasons else None,
        "currency": currency if not reasons else None,
        "reasons": reasons,
        "provider_called": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gallery-plan", required=True, type=Path)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    args = parser.parse_args()
    try:
        result = evaluate_generation_gate(args.gallery_plan, args.ledger, args.run_id, args.schema)
    except (OSError, GenerationGateError) as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "READY_FOR_GENERATION" else 1


if __name__ == "__main__":
    raise SystemExit(main())
