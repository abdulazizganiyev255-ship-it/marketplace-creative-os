import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from append_run_event import append_approval_event
from check_generation_gate import evaluate_generation_gate, GenerationGateError


RUN_ID = "run-gate-test"


def make_event(scope, decision, plan_hash, event_id, approval_id, call_limit=None):
    payload = {
        "approval_id": approval_id,
        "scope": scope,
        "decision": decision,
        "plan_sha256": plan_hash,
        "evidence": f"Human {decision.lower()} for {scope}",
    }
    if call_limit is not None:
        payload["authorized_call_limit"] = call_limit
    if scope == "paid_generation" and decision == "APPROVED":
        payload["authorized_spend"] = 25000
        payload["currency"] = "UZS"
    return {
        "event_id": event_id,
        "run_id": RUN_ID,
        "event_type": "approval.recorded",
        "timestamp": "2026-12-19T00:00:00+00:00",
        "actor": "test-human",
        "payload": payload,
    }


class GenerationGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.plan_path = self.root / "gallery-plan.json"
        self.ledger_path = self.root / "approval-events.jsonl"
        self.plan = {"run_id": RUN_ID, "slides": [{"slot_id": "hero"}]}
        self.write_plan()

    def tearDown(self):
        self.tmp.cleanup()

    def write_plan(self):
        self.plan_path.write_text(json.dumps(self.plan, sort_keys=True), encoding="utf-8")
        return hashlib.sha256(self.plan_path.read_bytes()).hexdigest()

    def append(self, scope, decision, event_id, approval_id, call_limit=None):
        digest = hashlib.sha256(self.plan_path.read_bytes()).hexdigest()
        append_approval_event(
            self.ledger_path,
            make_event(scope, decision, digest, event_id, approval_id, call_limit),
            expected_plan_sha256=digest,
        )

    def test_empty_ledger_blocks_generation_without_provider_call(self):
        result = evaluate_generation_gate(self.plan_path, self.ledger_path, RUN_ID)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["authorized_call_limit"], 0)
        self.assertFalse(result["provider_called"])

    def test_plan_approval_alone_is_not_enough(self):
        self.append("plan", "APPROVED", "evt-1", "apr-1")
        result = evaluate_generation_gate(self.plan_path, self.ledger_path, RUN_ID)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("paid_generation", " ".join(result["reasons"]))

    def test_exact_plan_and_paid_generation_approvals_open_gate(self):
        self.append("plan", "APPROVED", "evt-1", "apr-1")
        self.append("paid_generation", "APPROVED", "evt-2", "apr-2", call_limit=3)
        result = evaluate_generation_gate(self.plan_path, self.ledger_path, RUN_ID)
        self.assertEqual(result["status"], "READY_FOR_GENERATION")
        self.assertEqual(result["authorized_call_limit"], 3)
        self.assertFalse(result["provider_called"])

    def test_modified_plan_invalidates_prior_approvals(self):
        self.append("plan", "APPROVED", "evt-1", "apr-1")
        self.append("paid_generation", "APPROVED", "evt-2", "apr-2", call_limit=3)
        self.plan["slides"].append({"slot_id": "new-slide"})
        self.write_plan()
        result = evaluate_generation_gate(self.plan_path, self.ledger_path, RUN_ID)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["authorized_call_limit"], 0)

    def test_latest_changes_requested_decision_closes_gate(self):
        self.append("plan", "APPROVED", "evt-1", "apr-1")
        self.append("paid_generation", "APPROVED", "evt-2", "apr-2", call_limit=3)
        self.append("paid_generation", "CHANGES_REQUESTED", "evt-3", "apr-3")
        result = evaluate_generation_gate(self.plan_path, self.ledger_path, RUN_ID)
        self.assertEqual(result["status"], "BLOCKED")

    def test_corrupted_ledger_fails_closed(self):
        self.append("plan", "APPROVED", "evt-1", "apr-1")
        self.ledger_path.write_text(self.ledger_path.read_text() + "{broken}\n", encoding="utf-8")
        with self.assertRaisesRegex(GenerationGateError, "integrity validation"):
            evaluate_generation_gate(self.plan_path, self.ledger_path, RUN_ID)

    def test_wrong_run_id_is_rejected(self):
        with self.assertRaisesRegex(GenerationGateError, "run_id"):
            evaluate_generation_gate(self.plan_path, self.ledger_path, "run-other")


if __name__ == "__main__":
    unittest.main()
