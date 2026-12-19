import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class RunManifestContracts(unittest.TestCase):
    def test_run_manifest_schema_is_valid_and_strict(self):
        schema = json.loads((ROOT / "schemas/run-manifest.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        self.assertTrue({
            "schema_version", "run_id", "created_at", "status", "product",
            "artifacts", "assets", "generation_runs", "approvals", "quality_reports"
        } <= set(schema["required"]))

    def test_manifest_requires_traceable_original_asset_and_artifacts(self):
        schema = json.loads((ROOT / "schemas/run-manifest.schema.json").read_text(encoding="utf-8"))
        manifest = {
            "schema_version": "1.0",
            "run_id": "run-2026-0001",
            "created_at": "2026-12-19T10:00:00Z",
            "status": "READY_FOR_GENERATION",
            "product": {"brand": "Example", "name": "Example SKU", "variant": "Original"},
            "artifacts": {
                "product_truth": {"path": "product-truth.json", "sha256": "a" * 64},
                "conversion_map": {"path": "conversion-map.json", "sha256": "b" * 64},
                "style_lock": {"path": "style-lock.json", "sha256": "c" * 64},
                "gallery_plan": {"path": "gallery-plan.json", "sha256": "f" * 64}
            },
            "assets": [{
                "asset_id": "source-01",
                "role": "original_product",
                "path": "assets/source.png",
                "sha256": "d" * 64,
                "media_type": "image/png",
                "bytes": 1024,
                "immutable": True
            }],
            "generation_runs": [],
            "approvals": [
                {"approval_id": "approval-plan", "scope": "plan", "decision": "APPROVED", "recorded_at": "2026-12-19T10:01:00Z", "evidence": "Approved plan hash", "plan_sha256": "f" * 64},
                {"approval_id": "approval-paid", "scope": "paid_generation", "decision": "APPROVED", "recorded_at": "2026-12-19T10:02:00Z", "evidence": "Authorized paid calls", "plan_sha256": "f" * 64, "authorized_call_limit": 3, "authorized_spend": 2.0, "currency": "USD"}
            ],
            "quality_reports": []
        }
        self.assertEqual(list(Draft202012Validator(schema).iter_errors(manifest)), [])
        manifest["assets"][0]["sha256"] = "not-a-hash"
        self.assertTrue(list(Draft202012Validator(schema).iter_errors(manifest)))

    def test_generation_ready_requires_plan_and_paid_call_approval(self):
        schema = json.loads((ROOT / "schemas/run-manifest.schema.json").read_text(encoding="utf-8"))
        manifest = {
            "schema_version": "1.0",
            "run_id": "run-2026-0003",
            "created_at": "2026-12-19T10:00:00Z",
            "status": "READY_FOR_GENERATION",
            "product": {"brand": "Example", "name": "Example SKU", "variant": "Original"},
            "artifacts": {
                "product_truth": {"path": "product-truth.json", "sha256": "a" * 64},
                "conversion_map": {"path": "conversion-map.json", "sha256": "b" * 64},
                "style_lock": {"path": "style-lock.json", "sha256": "c" * 64},
                "gallery_plan": {"path": "gallery-plan.json", "sha256": "f" * 64}
            },
            "assets": [{
                "asset_id": "source-01", "role": "original_product",
                "path": "assets/source.png", "sha256": "d" * 64,
                "media_type": "image/png", "bytes": 1024, "immutable": True
            }],
            "generation_runs": [],
            "approvals": [
                {"approval_id": "plan", "scope": "plan", "decision": "APPROVED", "recorded_at": "2026-12-19T10:01:00Z", "evidence": "Plan hash approved", "plan_sha256": "f" * 64}
            ],
            "quality_reports": []
        }
        self.assertTrue(list(Draft202012Validator(schema).iter_errors(manifest)))

    def test_manifest_rejects_approved_state_without_audit_report(self):
        schema = json.loads((ROOT / "schemas/run-manifest.schema.json").read_text(encoding="utf-8"))
        manifest = {
            "schema_version": "1.0",
            "run_id": "run-2026-0002",
            "created_at": "2026-12-19T10:00:00Z",
            "status": "APPROVED",
            "product": {"brand": "Example", "name": "Example SKU", "variant": "Original"},
            "artifacts": {
                "product_truth": {"path": "product-truth.json", "sha256": "a" * 64},
                "conversion_map": {"path": "conversion-map.json", "sha256": "b" * 64},
                "style_lock": {"path": "style-lock.json", "sha256": "c" * 64},
                "gallery_plan": {"path": "gallery-plan.json", "sha256": "f" * 64}
            },
            "assets": [{
                "asset_id": "source-01", "role": "original_product",
                "path": "assets/source.png", "sha256": "d" * 64,
                "media_type": "image/png", "bytes": 1024, "immutable": True
            }],
            "generation_runs": [],
            "approvals": [],
            "quality_reports": []
        }
        self.assertTrue(list(Draft202012Validator(schema).iter_errors(manifest)))


if __name__ == "__main__":
    unittest.main()
