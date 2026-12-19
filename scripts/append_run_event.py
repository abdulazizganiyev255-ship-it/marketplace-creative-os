#!/usr/bin/env python3
"""Append plan-bound approval events to an immutable JSONL ledger."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCHEMA = ROOT / "schemas" / "run-event.schema.json"


class EventLogError(ValueError):
    """Raised when an event cannot be safely appended."""


@contextmanager
def _exclusive_lock(lock_path: Path) -> Iterator[None]:
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+b") as lock_file:
        if lock_file.seek(0, os.SEEK_END) == 0:
            lock_file.write(b"0")
            lock_file.flush()
        lock_file.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(lock_file.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def _canonical_json(value: dict[str, Any]) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def _event_digest(event: dict[str, Any]) -> str:
    unsigned = {key: value for key, value in event.items() if key != "event_hash"}
    return hashlib.sha256(_canonical_json(unsigned)).hexdigest()

def _read_existing(path: Path, validator: Draft202012Validator, expected_run_id: str) -> tuple[set[str], set[str], str]:
    event_ids: set[str] = set()
    approval_ids: set[str] = set()
    previous_hash = "0" * 64
    if not path.exists():
        return event_ids, approval_ids, previous_hash
    raw = path.read_bytes()
    if raw and not raw.endswith(b"\n"):
        raise EventLogError("existing ledger has an incomplete final line; refusing to append")
    for line_number, raw_line in enumerate(raw.splitlines(), start=1):
        if not raw_line.strip():
            raise EventLogError(f"blank line in ledger at line {line_number}")
        try:
            item = json.loads(raw_line)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise EventLogError(f"corrupt ledger at line {line_number}: {exc}") from exc
        if not isinstance(item, dict):
            raise EventLogError(f"invalid event structure at line {line_number}")
        errors = sorted(validator.iter_errors(item), key=lambda err: list(err.absolute_path))
        if errors:
            detail = "; ".join(f"{list(err.absolute_path)}: {err.message}" for err in errors)
            raise EventLogError(f"historical event schema validation failed at line {line_number}: {detail}")
        if "previous_event_hash" not in item or "event_hash" not in item:
            raise EventLogError(f"legacy or unchained ledger record at line {line_number}; explicit migration is required")
        if item["run_id"] != expected_run_id:
            raise EventLogError(f"run_id mismatch at line {line_number}; a ledger may contain exactly one run")
        if item["previous_event_hash"] != previous_hash:
            raise EventLogError(f"hash-chain predecessor mismatch at line {line_number}")
        calculated_hash = _event_digest(item)
        if item["event_hash"] != calculated_hash:
            raise EventLogError(f"event hash mismatch at line {line_number}")
        event_id = item["event_id"]
        approval_id = item["payload"]["approval_id"]
        if event_id in event_ids or approval_id in approval_ids:
            raise EventLogError(f"duplicate identifier already exists at line {line_number}")
        event_ids.add(event_id)
        approval_ids.add(approval_id)
        previous_hash = calculated_hash
    return event_ids, approval_ids, previous_hash

def append_approval_event(ledger_path: Path, event: dict[str, Any], expected_plan_sha256: str, schema_path: Path | None = None) -> None:
    schema_file = schema_path or DEFAULT_SCHEMA
    schema = json.loads(schema_file.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    if event["payload"]["plan_sha256"].lower() != expected_plan_sha256.lower():
        raise EventLogError("approval plan_sha256 does not match the currently frozen Gallery Plan")
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    with _exclusive_lock(ledger_path.with_name(ledger_path.name + ".lock")):
        event_ids, approval_ids, previous_hash = _read_existing(ledger_path, validator, event["run_id"])
        if event["event_id"] in event_ids:
            raise EventLogError(f"duplicate event_id: {event['event_id']}")
        if event["payload"]["approval_id"] in approval_ids:
            raise EventLogError(f"duplicate approval_id: {event['payload']['approval_id']}")
        record_data = dict(event)
        record_data["previous_event_hash"] = previous_hash
        record_data["event_hash"] = _event_digest(record_data)
        errors = sorted(validator.iter_errors(record_data), key=lambda err: list(err.absolute_path))
        if errors:
            detail = "; ".join(f"{list(err.absolute_path)}: {err.message}" for err in errors)
            raise EventLogError(f"event schema validation failed: {detail}")
        record = _canonical_json(record_data) + b"\n"
        fd = os.open(ledger_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            if os.write(fd, record) != len(record):
                raise EventLogError("short write while appending event; inspect ledger before retrying")
            os.fsync(fd)
        finally:
            os.close(fd)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--event-id", required=True)
    parser.add_argument("--approval-id", required=True)
    parser.add_argument("--actor", required=True)
    parser.add_argument("--scope", required=True, choices=["plan", "representative", "gallery", "release", "paid_generation"])
    parser.add_argument("--decision", required=True, choices=["APPROVED", "CHANGES_REQUESTED", "REJECTED"])
    parser.add_argument("--gallery-plan", required=True, type=Path, help="Frozen Gallery Plan file; its SHA-256 is calculated locally")
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--authorized-call-limit", type=int)
    parser.add_argument("--authorized-spend", type=float)
    parser.add_argument("--currency")
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    args = parser.parse_args()
    try:
        plan_digest = hashlib.sha256(args.gallery_plan.read_bytes()).hexdigest()
    except OSError as exc:
        print(f"REJECTED: cannot read Gallery Plan: {exc}", file=sys.stderr)
        return 2

    event = {
        "event_id": args.event_id,
        "run_id": args.run_id,
        "event_type": "approval.recorded",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "actor": args.actor,
        "payload": {
            "approval_id": args.approval_id,
            "scope": args.scope,
            "decision": args.decision,
            "plan_sha256": plan_digest,
            "authorized_spend": args.authorized_spend,
            "currency": args.currency,
            "evidence": args.evidence
        }
    }
    if args.authorized_call_limit is not None:
        event["payload"]["authorized_call_limit"] = args.authorized_call_limit
    try:
        append_approval_event(args.ledger, event, plan_digest, args.schema)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"REJECTED: {exc}", file=sys.stderr)
        return 2
    print(f"APPENDED: {args.event_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
