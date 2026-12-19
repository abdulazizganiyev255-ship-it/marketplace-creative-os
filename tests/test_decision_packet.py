import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from create_run_workspace import create_run_workspace
from build_decision_packet import build_decision_packet, write_decision_packet, DecisionPacketError
from append_run_event import append_approval_event
from check_generation_gate import evaluate_generation_gate


REVISION = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()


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
        expected_plan_bytes = (json.dumps(plan, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        self.assertEqual(packet["draft_gallery_plan_sha256"], hashlib.sha256(expected_plan_bytes).hexdigest())

    def test_product_truth_generates_evidence_bounded_packet(self):
        self.add_truth()
        packet, plan = build_decision_packet(self.run_root)
        self.assertEqual(packet["decision_status"], "READY_FOR_HUMAN_REVIEW")
        self.assertFalse(packet["approval_gate"]["generation_allowed"])
        self.assertTrue(packet["evidence_status"]["conditional_claims"])
        claim_slide = next(item for item in plan["slides"] if item["slot_id"] == "claim-review")
        self.assertEqual(claim_slide["status"], "BLOCKED_NO_EVIDENCE_BACKED_ALLOWED_CLAIMS")
        self.assertFalse(claim_slide["copy_approved"])
        self.assertEqual(plan["slot_count"], 5)

    def test_allowed_claim_without_evidence_is_not_usable_for_copy(self):
        target = self.add_truth()
        truth = json.loads(target.read_text(encoding="utf-8"))
        truth["claims"][0]["status"] = "allowed"
        truth["claims"][0]["evidence"] = None
        target.write_text(json.dumps(truth), encoding="utf-8")
        packet, plan = build_decision_packet(self.run_root)
        claim_slide = next(item for item in plan["slides"] if item["slot_id"] == "claim-review")
        self.assertEqual(claim_slide["status"], "BLOCKED_NO_EVIDENCE_BACKED_ALLOWED_CLAIMS")
        self.assertTrue(packet["evidence_status"]["allowed_claims_missing_evidence"])
        self.assertFalse(claim_slide["copy_approved"])

    def test_source_images_are_preflighted_and_bound_to_plan_hash(self):
        asset_dir = self.run_root / "07-source-assets"
        asset_dir.mkdir(exist_ok=True)
        source = asset_dir / "packshot.png"
        Image.new("RGB", (256, 256), "white").save(source, format="PNG")
        self.intake["source_asset_files"] = ["07-source-assets/packshot.png"]
        self.write_intake()
        self.add_truth()
        packet, plan = build_decision_packet(self.run_root)
        checked = packet["evidence_status"]["source_asset_preflight"]
        self.assertEqual(len(checked), 1)
        self.assertEqual(checked[0]["validation"], "PASS")
        self.assertEqual(checked[0]["format"], "PNG")
        self.assertEqual(plan["source_digests"]["source_asset_sha256"], [checked[0]["sha256"]])
        self.assertNotIn("No original product image passed preflight", packet["production_blockers"])

    def test_missing_or_unsafe_source_image_blocks_packet(self):
        self.intake["source_asset_files"] = ["07-source-assets/missing.png"]
        self.write_intake()
        with self.assertRaises(DecisionPacketError):
            build_decision_packet(self.run_root)
        self.intake["source_asset_files"] = ["../../outside.png"]
        self.write_intake()
        with self.assertRaises(DecisionPacketError):
            build_decision_packet(self.run_root)

    def test_symlinked_product_truth_is_rejected(self):
        outside = self.base / "truth.json"
        outside.write_bytes(self.truth_source.read_bytes())
        target = self.run_root / "03-product-truth" / "product-truth.json"
        try:
            target.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks are unavailable on this platform")
        with self.assertRaisesRegex(DecisionPacketError, "symbolic-link"):
            build_decision_packet(self.run_root)

    def test_customer_requested_gallery_size_is_respected_without_seven_slot_default(self):
        self.intake["deliverables"]["gallery_slots"] = 6
        self.write_intake()
        self.add_truth()
        packet, plan = build_decision_packet(self.run_root)
        self.assertEqual(plan["slot_count"], 6)
        self.assertEqual(plan["slot_count_source"], "customer_request")
        self.assertEqual(len(plan["slides"]), 6)

    def test_packet_hash_is_accepted_by_real_approval_gate(self):
        self.add_truth()
        packet, plan = build_decision_packet(self.run_root)
        _, plan_path = write_decision_packet(self.run_root, packet, plan)
        digest = packet["draft_gallery_plan_sha256"]
        ledger = self.run_root / "06-approvals" / "events.jsonl"
        for scope, event_id, approval_id, limit in (
            ("plan", "evt-plan", "apr-plan", None),
            ("paid_generation", "evt-paid", "apr-paid", 1),
        ):
            payload = {
                "approval_id": approval_id,
                "scope": scope,
                "decision": "APPROVED",
                "plan_sha256": digest,
                "evidence": "Explicit test approval for exact persisted plan",
            }
            if limit is not None:
                payload["authorized_call_limit"] = limit
                payload["authorized_spend"] = 25000
                payload["currency"] = "UZS"
            event = {
                "event_id": event_id,
                "run_id": self.run_id,
                "event_type": "approval.recorded",
                "timestamp": "2026-12-19T00:00:00+00:00",
                "actor": "test-human",
                "payload": payload,
            }
            append_approval_event(ledger, event, expected_plan_sha256=digest)
        result = evaluate_generation_gate(plan_path, ledger, self.run_id)
        self.assertEqual(result["status"], "READY_FOR_GENERATION")
        self.assertEqual(result["gallery_plan_sha256"], digest)
        self.assertEqual(result["authorized_call_limit"], 1)
        self.assertFalse(result["provider_called"])

    def test_product_identity_mismatch_fails_closed(self):
        self.add_truth()
        self.intake["product"]["variant"] = "Different package"
        self.write_intake()
        with self.assertRaisesRegex(DecisionPacketError, "product identity mismatch"):
            build_decision_packet(self.run_root)

    def test_missing_variant_in_product_truth_blocks_identity_match(self):
        target = self.add_truth()
        truth = json.loads(target.read_text(encoding="utf-8"))
        truth["identity"]["variant"] = None
        target.write_text(json.dumps(truth), encoding="utf-8")
        with self.assertRaisesRegex(DecisionPacketError, "missing intake identity field variant"):
            build_decision_packet(self.run_root)

    def test_writes_packet_and_plan_once_without_mutating_repository(self):
        self.add_truth()
        repository_entries_before = set(ROOT.iterdir())
        packet, plan = build_decision_packet(self.run_root)
        packet_path, plan_path = write_decision_packet(self.run_root, packet, plan)
        self.assertTrue(packet_path.is_file())
        self.assertTrue(plan_path.is_file())
        saved_packet = json.loads(packet_path.read_text(encoding="utf-8"))
        saved_plan = json.loads(plan_path.read_text(encoding="utf-8"))
        self.assertEqual(saved_packet["draft_gallery_plan_sha256"], packet["draft_gallery_plan_sha256"])
        self.assertEqual(saved_plan, plan)
        self.assertEqual(packet["draft_gallery_plan_sha256"], hashlib.sha256(plan_path.read_bytes()).hexdigest())
        self.assertEqual(packet["evidence_status"]["product_truth_sha256"], hashlib.sha256(
            (self.run_root / "03-product-truth" / "product-truth.json").read_bytes()
        ).hexdigest())
        self.assertEqual(set(ROOT.iterdir()), repository_entries_before)

    def test_invalid_intake_schema_is_rejected(self):
        self.intake["unapproved_extra_field"] = "must fail"
        self.write_intake()
        with self.assertRaisesRegex(DecisionPacketError, "invalid order intake"):
            build_decision_packet(self.run_root)

    def test_invalid_or_unavailable_run_context_revision_is_rejected(self):
        context_path = self.run_root / "run-context.json"
        context = json.loads(context_path.read_text(encoding="utf-8"))
        context["repository_revision"] = "f" * 40
        context_path.write_text(json.dumps(context), encoding="utf-8")
        with self.assertRaisesRegex(DecisionPacketError, "not an available commit"):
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
        packet, plan = build_decision_packet(self.run_root)
        with self.assertRaises(FileExistsError):
            write_decision_packet(self.run_root, packet, plan)
        self.assertEqual((output_dir / "decision-packet.json").read_text(encoding="utf-8"), "keep")
        self.assertFalse((output_dir / "draft-gallery-plan.json").exists())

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
