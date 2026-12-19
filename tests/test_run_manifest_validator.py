import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_run_manifest import validate_manifest
from preflight_image_asset import inspect_image
from PIL import Image


def valid_manifest():
    return {
        "schema_version": "1.0",
        "run_id": "run-test-0001",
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
            "media_type": "image/png", "bytes": 4, "immutable": True
        }],
        "generation_runs": [],
        "approvals": [
            {"approval_id": "approval-plan", "scope": "plan", "decision": "APPROVED", "recorded_at": "2026-12-19T10:01:00Z", "evidence": "Approved plan hash", "plan_sha256": "f" * 64},
            {"approval_id": "approval-paid", "scope": "paid_generation", "decision": "APPROVED", "recorded_at": "2026-12-19T10:02:00Z", "evidence": "Authorized paid calls", "plan_sha256": "f" * 64, "authorized_call_limit": 3, "authorized_spend": 2.0, "currency": "USD"}
        ],
        "quality_reports": []
    }


class RunManifestValidatorTests(unittest.TestCase):
    def test_accepts_valid_manifest(self):
        self.assertEqual(validate_manifest(valid_manifest()), [])

    def test_rejects_stale_plan_approval_and_duplicate_event_ids(self):
        data = valid_manifest()
        data["approvals"][0]["plan_sha256"] = "9" * 64
        data["approvals"].append(dict(data["approvals"][0]))
        errors = validate_manifest(data)
        self.assertTrue(any("plan_sha256 mismatch" in e for e in errors))
        self.assertTrue(any("duplicate approval_id" in e for e in errors))

    def test_rejects_ready_state_without_original_product_asset(self):
        data = valid_manifest()
        data["assets"] = []
        self.assertTrue(validate_manifest(data))

    def test_rejects_duplicate_asset_ids_and_dangling_lineage(self):
        data = valid_manifest()
        data["assets"].append({
            "asset_id": "source-01", "role": "generated_scene",
            "path": "assets/scene.png", "sha256": "e" * 64,
            "media_type": "image/png", "bytes": 8, "immutable": False,
            "derived_from": ["missing-parent"]
        })
        errors = validate_manifest(data)
        self.assertTrue(any("duplicate asset_id" in e for e in errors))
        self.assertTrue(any("unknown derived_from asset_id" in e for e in errors))

    def test_preflight_record_must_match_manifest_asset_metadata(self):
        data = valid_manifest()
        data["assets"][0]["preflight"] = {
            "validation": "PASS", "mime_type": "image/png", "format": "PNG",
            "byte_size": 4, "sha256": "d" * 64, "width": 256, "height": 256,
            "raw_width": 256, "raw_height": 256, "exif_orientation": 1, "has_alpha": False
        }
        self.assertEqual(validate_manifest(data), [])
        data["assets"][0]["preflight"]["sha256"] = "e" * 64
        self.assertTrue(any("preflight sha256 mismatch" in e for e in validate_manifest(data)))

    def test_verify_files_rechecks_preflight_hash_and_decoded_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            image_path = root / "source.png"
            Image.new("RGB", (256, 256), "white").save(image_path, format="PNG")
            result = inspect_image(image_path)
            data = valid_manifest()
            for name, payload in {
                "product-truth.json": b"truth",
                "conversion-map.json": b"map",
                "style-lock.json": b"style",
                "gallery-plan.json": b"plan"
            }.items():
                (root / name).write_bytes(payload)
            for key, name in {
                "product_truth": "product-truth.json",
                "conversion_map": "conversion-map.json",
                "style_lock": "style-lock.json",
                "gallery_plan": "gallery-plan.json"
            }.items():
                data["artifacts"][key]["sha256"] = hashlib.sha256((root / name).read_bytes()).hexdigest()
            for approval in data["approvals"]:
                if approval["scope"] in {"plan", "paid_generation"}:
                    approval["plan_sha256"] = data["artifacts"]["gallery_plan"]["sha256"]
            asset = data["assets"][0]
            asset.update({
                "path": "source.png", "sha256": result["sha256"],
                "media_type": result["mime_type"], "bytes": result["byte_size"],
                "width": result["width"], "height": result["height"],
                "preflight": {key: result[key] for key in (
                    "validation", "mime_type", "format", "byte_size", "sha256",
                    "width", "height", "raw_width", "raw_height",
                    "exif_orientation", "has_alpha"
                )}
            })
            self.assertEqual(validate_manifest(data, root=root, verify_files=True), [])
            Image.new("RGB", (300, 256), "black").save(image_path, format="PNG")
            errors = validate_manifest(data, root=root, verify_files=True)
            self.assertTrue(any("mismatch" in error or "preflight" in error for error in errors))

    def test_legacy_assets_without_preflight_remain_compatible(self):
        self.assertEqual(validate_manifest(valid_manifest()), [])

    def test_verify_files_checks_real_sha256_and_blocks_path_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            asset = root / "assets" / "source.png"
            asset.parent.mkdir()
            asset.write_bytes(b"real")
            data = valid_manifest()
            for name, payload in {
                "product-truth.json": b"truth",
                "conversion-map.json": b"map",
                "style-lock.json": b"style",
                "gallery-plan.json": b"plan"
            }.items():
                (root / name).write_bytes(payload)
            data["artifacts"]["product_truth"]["sha256"] = hashlib.sha256(b"truth").hexdigest()
            data["artifacts"]["conversion_map"]["sha256"] = hashlib.sha256(b"map").hexdigest()
            data["artifacts"]["style_lock"]["sha256"] = hashlib.sha256(b"style").hexdigest()
            data["artifacts"]["gallery_plan"]["sha256"] = hashlib.sha256(b"plan").hexdigest()
            for approval in data["approvals"]:
                if approval["scope"] in {"plan", "paid_generation"}:
                    approval["plan_sha256"] = data["artifacts"]["gallery_plan"]["sha256"]
            data["assets"][0].update({
                "path": "assets/source.png",
                "sha256": hashlib.sha256(b"real").hexdigest(),
                "bytes": 4
            })
            self.assertEqual(validate_manifest(data, root=root, verify_files=True), [])
            data["assets"][0]["path"] = "../outside.png"
            self.assertTrue(any("escapes run root" in e for e in validate_manifest(data, root=root, verify_files=True)))


if __name__ == "__main__":
    unittest.main()
