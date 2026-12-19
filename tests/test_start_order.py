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
from start_order import start_order, OrderStartError
from build_decision_packet import build_decision_packet


REVISION = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()


class StartOrderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.request_path = self.base / "request.json"
        self.truth_path = ROOT / "examples" / "olimp-rocky-creatine" / "product-truth.json"
        self.request = {
            "run_id": "run-start-test",
            "customer_brief": "Create a fact-based Uzum product gallery for this exact item.",
            "product": {
                "brand": "Olimp Sport Nutrition",
                "name": "Rocky Athlete Creatine",
                "variant": "Black/orange tub shown in user screenshot",
                "sku": None
            },
            "marketplace": "Uzum",
            "locale": "uz-UZ",
            "deliverables": {"gallery": True},
            "budget": {"currency": "UZS", "max_amount": 200000},
            "constraints": ["Preserve original package"],
            "source_asset_files": []
        }
        self.write_request()

    def tearDown(self):
        self.tmp.cleanup()

    def write_request(self):
        self.request_path.write_text(json.dumps(self.request, ensure_ascii=False), encoding="utf-8")

    def test_one_command_stages_request_truth_and_immutable_original_image(self):
        image_path = self.base / "olimp-front.png"
        Image.new("RGB", (256, 256), "white").save(image_path, format="PNG")
        before = set(ROOT.iterdir())
        run_root = start_order(
            self.request_path, self.base / "orders", self.request["run_id"], REVISION,
            self.truth_path, [image_path],
        )
        self.assertEqual(set(ROOT.iterdir()), before)
        self.assertEqual(
            (run_root / "01-intake" / "order-request.submitted.json").read_bytes(),
            self.request_path.read_bytes(),
        )
        staged = run_root / "07-source-assets" / image_path.name
        self.assertEqual(hashlib.sha256(staged.read_bytes()).hexdigest(), hashlib.sha256(image_path.read_bytes()).hexdigest())
        staged_request = json.loads((run_root / "01-intake" / "order-request.json").read_text(encoding="utf-8"))
        self.assertEqual(staged_request["source_asset_files"], ["07-source-assets/olimp-front.png"])
        self.assertTrue((run_root / "03-product-truth" / "product-truth.json").is_file())
        packet, plan = build_decision_packet(run_root)
        self.assertEqual(packet["decision_status"], "READY_FOR_HUMAN_REVIEW")
        self.assertEqual(packet["evidence_status"]["source_asset_preflight"][0]["validation"], "PASS")
        self.assertFalse(packet["approval_gate"]["generation_allowed"])

    def test_rejects_case_insensitive_source_filename_collisions(self):
        first_dir = self.base / "first"
        second_dir = self.base / "second"
        first_dir.mkdir()
        second_dir.mkdir()
        first = first_dir / "Packshot.png"
        second = second_dir / "packshot.png"
        Image.new("RGB", (256, 256), "white").save(first, format="PNG")
        Image.new("RGB", (256, 256), "black").save(second, format="PNG")
        with self.assertRaisesRegex(OrderStartError, "case-insensitive"):
            start_order(self.request_path, self.base / "orders", self.request["run_id"], REVISION, source_assets=[first, second])
        self.assertFalse((self.base / "orders").exists())

    def test_rejects_identity_mismatch_before_creating_workspace(self):
        self.request["product"]["variant"] = "Wrong variant"
        self.write_request()
        with self.assertRaisesRegex(OrderStartError, "product identity mismatch"):
            start_order(self.request_path, self.base / "orders", self.request["run_id"], REVISION, self.truth_path)
        self.assertFalse((self.base / "orders" / self.request["run_id"]).exists())

    def test_rejects_run_id_mismatch_before_creating_workspace(self):
        with self.assertRaisesRegex(OrderStartError, "does not match"):
            start_order(self.request_path, self.base / "orders", "run-another", REVISION)
        self.assertFalse((self.base / "orders").exists())

    def test_rejects_prepopulated_asset_paths_to_avoid_unstaged_references(self):
        self.request["source_asset_files"] = ["07-source-assets/ghost.png"]
        self.write_request()
        with self.assertRaisesRegex(OrderStartError, "do not prefill source_asset_files"):
            start_order(self.request_path, self.base / "orders", self.request["run_id"], REVISION)
        self.assertFalse((self.base / "orders").exists())

    def test_rejects_symlinked_submitted_request(self):
        link = self.base / "request-link.json"
        try:
            link.symlink_to(self.request_path)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks are unavailable on this platform")
        with self.assertRaisesRegex(OrderStartError, "non-symlink"):
            start_order(link, self.base / "orders", self.request["run_id"], REVISION)
        self.assertFalse((self.base / "orders").exists())


if __name__ == "__main__":
    unittest.main()
