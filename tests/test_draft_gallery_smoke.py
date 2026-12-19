import hashlib
import json
import tempfile
import unittest
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from render_draft_gallery import GalleryRenderError, render_draft_gallery


class DraftGallerySmokeTest(unittest.TestCase):
    def test_renders_three_previews_without_modifying_source(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "run-demo"
            (root / "01-intake").mkdir(parents=True)
            (root / "03-product-truth").mkdir()
            (root / "05-creative-plan").mkdir()
            (root / "07-source-assets").mkdir()
            source_path = root / "07-source-assets" / "front.png"
            Image.new("RGB", (500, 700), (210, 180, 130)).save(source_path)
            source_bytes = source_path.read_bytes()
            source_hash = hashlib.sha256(source_bytes).hexdigest()
            plan = {
                "run_id": "run-demo",
                "product": {"brand": "Example Brand", "name": "Example Product", "variant": "Variant A"},
                "source_digests": {"source_asset_sha256": [source_hash]}
            }
            plan_bytes = (json.dumps(plan, ensure_ascii=False, indent=2) + "\n").encode()
            plan_path = root / "05-creative-plan" / "draft-gallery-plan.json"
            plan_path.write_bytes(plan_bytes)
            packet = {
                "run_id": "run-demo",
                "decision_status": "READY_FOR_HUMAN_REVIEW",
                "draft_gallery_plan_sha256": hashlib.sha256(plan_bytes).hexdigest(),
                "evidence_status": {"source_asset_preflight": [{
                    "path": "07-source-assets/front.png", "sha256": source_hash
                }]}
            }
            (root / "05-creative-plan" / "decision-packet.json").write_text(json.dumps(packet), encoding="utf-8")
            truth = {
                "facts": [
                    {"field": "quantity", "value": "500 g", "status": "source_reported"},
                    {"field": "guarantee", "value": "100% result", "status": "blocked"}
                ]
            }
            truth_bytes = json.dumps(truth).encode("utf-8")
            (root / "03-product-truth" / "product-truth.json").write_bytes(truth_bytes)
            packet["evidence_status"]["product_truth_sha256"] = hashlib.sha256(truth_bytes).hexdigest()
            (root / "05-creative-plan" / "decision-packet.json").write_text(json.dumps(packet), encoding="utf-8")
            (root / "run-context.json").write_text(json.dumps({
                "run_id": "run-demo",
                "repository_mutation_allowed": False,
                "repository_revision": "0" * 40
            }), encoding="utf-8")

            # Patch only the pinned-revision check boundary; all renderer I/O and image paths remain real.
            from unittest.mock import patch
            with patch("build_decision_packet.subprocess.run") as git_check:
                git_check.return_value.returncode = 0
                git_check.return_value.stdout = "commit\n"
                manifest = render_draft_gallery(root)

            self.assertEqual(manifest["status"], "DRAFT_PREVIEW_ONLY")
            self.assertEqual(len(manifest["outputs"]), 3)
            self.assertEqual(source_path.read_bytes(), source_bytes)
            self.assertTrue((root / "08-previews" / "01-hero.png").is_file())
            facts_preview = Image.open(root / "08-previews" / "02-product-facts.png")
            self.assertEqual(facts_preview.size, (1200, 1500))
            self.assertEqual(manifest["provider_called"], False)

    def test_refuses_stale_plan_digest(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "run-demo"
            (root / "05-creative-plan").mkdir(parents=True)
            plan_path = root / "05-creative-plan" / "draft-gallery-plan.json"
            plan_path.write_text('{"run_id":"run-demo"}', encoding="utf-8")
            packet_path = root / "05-creative-plan" / "decision-packet.json"
            packet_path.write_text(json.dumps({
                "run_id": "run-demo",
                "decision_status": "READY_FOR_HUMAN_REVIEW",
                "draft_gallery_plan_sha256": "0" * 64
            }), encoding="utf-8")
            (root / "run-context.json").write_text(json.dumps({
                "run_id": "run-demo",
                "repository_mutation_allowed": False,
                "repository_revision": "0" * 40
            }), encoding="utf-8")
            from unittest.mock import patch
            with patch("scripts.build_decision_packet.subprocess.run") as git_check:
                git_check.return_value.returncode = 0
                git_check.return_value.stdout = "commit\n"
                with self.assertRaises(GalleryRenderError):
                    render_draft_gallery(root)


if __name__ == "__main__":
    unittest.main()
