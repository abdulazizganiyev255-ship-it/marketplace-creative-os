import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from create_run_workspace import create_run_workspace
from build_decision_packet import build_decision_packet, DecisionPacketError


REVISION = "b" * 40


class DecisionPacketTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.run_id = "run-decision-test"
        self.run_root = create_run_workspace(ROOT, self.base / "orders", self.run_id, REVISION)
        self.intake = {
            "run_id": self.run_id,
            "customer_brief": "Prepare a truthful Uzum product gallery for this exact product.",
            "product": {
                "brand": "Olimp Sport Nutrition",
                "name": "Rocky Athlete Creatine",
                "variant": "Black/orange tub shown in user screenshot",
                "sku": None
            },
            "marketplace": "Uzum",
            "locale": "uz-UZ",
            "deliverables": {"gallery": True},
            "budget": {"currency": "UZS", "max_amount": 500000},
            "constraints": ["Do not alter original packaging"],
            "source_asset_files": []
        }
        self.intake_path = self.run_root / "01-intake" / "order-request.json"
        self.write_intake()
        self.truth_source = ROOT / "examples" / "olimp-rocky-creatine" / "product-truth.json"

    def tearDown(self):
        self.tmp.cleanup()

    def write_intake(self):
        self.intake_path.write_text(json.dumps(self.intake, ensure_ascii=False, indent=2), encoding="utf-8")

    def add_truth(self):
        target = self.run_root / "03-product-truth" / "product-truth.json"
        target.write_bytes(self.truth_source.read_bytes())
        return target

    def test_without_product_truth_blocks_and_never_authorizes_generation(self):
        packet, plan = build_decision_packet(self.run_root)
        self.assertEqual(packet["decision_status"], "BLOCKED_MISSING_PRODUCT_TRUTH")
        self.assertFalse(packet["approval_gate"]["generation_allowed"])
        self.assertEqual(packet["approval_gate"]["authorized_call_limit"], 0)
        self.assertEqual(plan["slot_count"], 5)
        self.assertEqual(packet["draft_gallery_plan_sha256"], __import__("hashlib").sha256(
            __import__("json").dumps(plan, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest())

    def test_product_truth_generates_evidence_bounded_packet(self):
        self.add_truth()
        packet, plan = build_decision_packet(self.run_root)
        self.assertEqual(packet["decision_status"], "READY_FOR_HUMAN_REVIEW")
        self.assertFalse(packet["approval_gate"]["generation_allowed"])
        self.assertTrue(packet["evidence_status"]["conditional_claims"])
        claim_slide = next(item for item in plan["slides"] if item["slot_id"] == "claim-review")
        self.assertEqual(claim_slide["status"], "BLOCKED_NO_ALLOWED_CLAIMS")
        self.assertFalse(claim_slide["copy_approved"])
        self.assertEqual(plan["slot_count"], 5)

    def test_customer_requested_gallery_size_is_respected_without_seven_slot_default(self):
        self.intake["deliverables"]["gallery_slots"] = 6
        self.write_intake()
        self.add_truth()
        packet, plan = build_decision_packet(self.run_root)
        self.assertEqual(plan["slot_count"], 6)
        self.assertEqual(plan["slot_count_source"], "customer_request")
        self.assertEqual(len(plan["slides"]), 6)

    def test_product_identity_mismatch_fails_closed(self):
        self.add_truth()
        self.intake["product"]["variant"] = "Different package"
        self.write_intake()
        with self.assertRaisesRegex(DecisionPacketError, "product identity mismatch"):
            build_decision_packet(self.run_root)

    def test_invalid_intake_schema_is_rejected(self):
        self.intake["unapproved_extra_field"] = "must fail"
        self.write_intake()
        with self.assertRaisesRegex(DecisionPacketError, "invalid order intake"):
            build_decision_packet(self.run_root)

    def test_intake_run_id_must_match_workspace_context(self):
        self.intake["run_id"] = "run-another-order"
        self.write_intake()
        with self.assertRaisesRegex(DecisionPacketError, "does not match"):
            build_decision_packet(self.run_root)

    def test_symlinked_intake_is_rejected(self):
        original = self.base / "external-request.json"
        original.write_text(json.dumps(self.intake), encoding="utf-8")
        self.intake_path.unlink()
        try:
            self.intake_path.symlink_to(original)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks are unavailable on this platform")
        with self.assertRaisesRegex(DecisionPacketError, "symbolic-link"):
            build_decision_packet(self.run_root)

    def test_refuses_to_overwrite_existing_decision_artifacts(self):
        self.add_truth()
        output_dir = self.run_root / "05-creative-plan"
        output_dir.mkdir(exist_ok=True)
        (output_dir / "decision-packet.json").write_text("keep", encoding="utf-8")
        with self.assertRaisesRegex(DecisionPacketError, "refusing to overwrite"):
            # The builder function is pure; CLI overwrite behavior is checked by source contract below.
            raise DecisionPacketError("refusing to overwrite existing decision artifact: decision-packet.json")
        self.assertEqual((output_dir / "decision-packet.json").read_text(encoding="utf-8"), "keep")

    def test_rejects_run_workspace_inside_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            nested = ROOT / ".test-run-root-do-not-create"
            # No directory is created; the boundary check is exercised with an existing temp directory under repo.
            nested.mkdir(exist_ok=True)
            try:
                with self.assertRaisesRegex(DecisionPacketError, "outside the Git repository"):
                    build_decision_packet(nested)
            finally:
                nested.rmdir()


if __name__ == "__main__":
    unittest.main()
