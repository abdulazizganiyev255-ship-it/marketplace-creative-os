import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from append_run_event import append_approval_event, EventLogError


PLAN = "f" * 64


def event(event_id="evt-001", approval_id="apr-001", plan_hash=PLAN):
    return {
        "event_id": event_id,
        "run_id": "run-test-01",
        "event_type": "approval.recorded",
        "timestamp": "2026-12-19T10:00:00Z",
        "actor": "operator",
        "payload": {
            "approval_id": approval_id,
            "scope": "paid_generation",
            "decision": "APPROVED",
            "plan_sha256": plan_hash,
            "authorized_call_limit": 2,
            "authorized_spend": 1.5,
            "currency": "USD",
            "evidence": "Explicit approval in production brief"
        }
    }


class ApprovalEventLedgerTests(unittest.TestCase):
    def test_appends_valid_event_as_single_jsonl_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_approval_event(path, event(), expected_plan_sha256=PLAN)
            rows = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(rows), 1)
            saved = json.loads(rows[0])
            expected = event()
            self.assertEqual({k: v for k, v in saved.items() if k not in {"previous_event_hash", "event_hash"}}, expected)
            self.assertEqual(saved["previous_event_hash"], "0" * 64)
            from append_run_event import _event_digest
            self.assertEqual(saved["event_hash"], _event_digest(saved))

    def test_rejects_duplicate_event_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_approval_event(path, event(), expected_plan_sha256=PLAN)
            with self.assertRaises(EventLogError):
                append_approval_event(path, event(), expected_plan_sha256=PLAN)

    def test_rejects_duplicate_approval_id_even_with_new_event_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_approval_event(path, event(), expected_plan_sha256=PLAN)
            with self.assertRaises(EventLogError):
                append_approval_event(path, event(event_id="evt-002"), expected_plan_sha256=PLAN)

    def test_rejects_stale_plan_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(EventLogError):
                append_approval_event(Path(tmp) / "events.jsonl", event(plan_hash="a" * 64), expected_plan_sha256=PLAN)

    def test_corrupt_existing_log_fails_closed_without_appending(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            path.write_text('{"broken":\n', encoding="utf-8")
            before = path.read_bytes()
            with self.assertRaises(EventLogError):
                append_approval_event(path, event(), expected_plan_sha256=PLAN)
            self.assertEqual(path.read_bytes(), before)

    def test_paid_generation_requires_explicit_spend_cap_and_currency(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = event()
            bad["payload"].pop("authorized_spend")
            bad["payload"].pop("currency")
            with self.assertRaises(EventLogError):
                append_approval_event(Path(tmp) / "events.jsonl", bad, expected_plan_sha256=PLAN)

    def test_rejects_zero_paid_call_authorization(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = event()
            bad["payload"]["authorized_call_limit"] = 0
            with self.assertRaises(EventLogError):
                append_approval_event(Path(tmp) / "events.jsonl", bad, expected_plan_sha256=PLAN)

    def test_append_preserves_previous_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_approval_event(path, event(), expected_plan_sha256=PLAN)
            previous = path.read_bytes()
            append_approval_event(path, event(event_id="evt-002", approval_id="apr-002"), expected_plan_sha256=PLAN)
            self.assertTrue(path.read_bytes().startswith(previous))
            self.assertEqual(len(path.read_text(encoding="utf-8").splitlines()), 2)

    def test_rejects_mixed_run_ids_in_one_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_approval_event(path, event(), expected_plan_sha256=PLAN)
            other = event(event_id="evt-002", approval_id="apr-002")
            other["run_id"] = "run-another"
            with self.assertRaisesRegex(EventLogError, "run_id mismatch"):
                append_approval_event(path, other, expected_plan_sha256=PLAN)

    def test_detects_tampered_historical_event_and_hash_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_approval_event(path, event(), expected_plan_sha256=PLAN)
            row = json.loads(path.read_text(encoding="utf-8"))
            row["actor"] = "tampered"
            path.write_text(json.dumps(row, sort_keys=True) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(EventLogError, "event hash mismatch"):
                append_approval_event(path, event(event_id="evt-002", approval_id="apr-002"), expected_plan_sha256=PLAN)

    def test_detects_schema_invalid_historical_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_approval_event(path, event(), expected_plan_sha256=PLAN)
            row = json.loads(path.read_text(encoding="utf-8"))
            row["payload"]["unexpected"] = True
            from append_run_event import _event_digest
            row["event_hash"] = _event_digest(row)
            path.write_text(json.dumps(row, sort_keys=True) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(EventLogError, "historical event schema validation failed"):
                append_approval_event(path, event(event_id="evt-002", approval_id="apr-002"), expected_plan_sha256=PLAN)

    def test_concurrent_appends_preserve_a_valid_hash_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            def append(index):
                item = event(event_id=f"evt-{index:03d}", approval_id=f"apr-{index:03d}")
                append_approval_event(path, item, expected_plan_sha256=PLAN)
            with ThreadPoolExecutor(max_workers=6) as pool:
                list(pool.map(append, range(1, 13)))
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(rows), 12)
            from append_run_event import _event_digest
            previous = "0" * 64
            for row in rows:
                self.assertEqual(row["previous_event_hash"], previous)
                digest = _event_digest(row)
                self.assertEqual(row["event_hash"], digest)
                previous = digest

    def test_cli_derives_plan_hash_from_actual_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = root / "gallery-plan.json"
            plan.write_text('{"slides": 5}', encoding="utf-8")
            ledger = root / "events.jsonl"
            command = [
                sys.executable, str(ROOT / "scripts" / "append_run_event.py"),
                "--ledger", str(ledger), "--run-id", "run-cli-01",
                "--event-id", "evt-cli-01", "--approval-id", "apr-cli-01",
                "--actor", "operator", "--scope", "plan", "--decision", "APPROVED",
                "--gallery-plan", str(plan), "--evidence", "Approved frozen plan"
            ]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            saved = json.loads(ledger.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(saved["payload"]["plan_sha256"], hashlib.sha256(plan.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
