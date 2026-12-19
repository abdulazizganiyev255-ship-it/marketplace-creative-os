import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class RunEventContracts(unittest.TestCase):
    def test_event_schema_is_valid_and_strict(self):
        schema = json.loads((ROOT / "schemas/run-event.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        self.assertEqual(schema["properties"]["event_type"]["const"], "approval.recorded")
        self.assertFalse(schema["additionalProperties"])

    def test_approved_paid_generation_requires_positive_call_limit(self):
        schema = json.loads((ROOT / "schemas/run-event.schema.json").read_text(encoding="utf-8"))
        event = {
            "event_id": "evt-1", "run_id": "run-1", "event_type": "approval.recorded",
            "timestamp": "2026-12-19T10:00:00Z", "actor": "operator",
            "payload": {
                "approval_id": "apr-1", "scope": "paid_generation", "decision": "APPROVED",
                "plan_sha256": "f" * 64, "evidence": "Approved"
            }
        }
        validator = Draft202012Validator(schema)
        self.assertTrue(list(validator.iter_errors(event)))
        event["payload"]["authorized_call_limit"] = 1
        self.assertTrue(list(validator.iter_errors(event)), "spend ceiling and currency must still be required")
        event["payload"]["authorized_spend"] = 15000
        event["payload"]["currency"] = "UZS"
        self.assertEqual(list(validator.iter_errors(event)), [])


if __name__ == "__main__":
    unittest.main()
