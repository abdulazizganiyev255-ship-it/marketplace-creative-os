import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ProductFidelityCompositorContracts(unittest.TestCase):
    def test_skill_protects_source_geometry_copy_and_export(self):
        skill = (ROOT / "skills/product-fidelity-compositor/SKILL.md").read_text(encoding="utf-8").lower()
        for phrase in [
            "immutable", "checksum", "original", "geometry", "label",
            "100%", "deterministic", "safe", "dimensions", "color mode",
            "file integrity", "hard-fail", "aspect ratio", "dimension mismatch",
            "occlusion", "bounding box"
        ]:
            self.assertIn(phrase, skill)

    def test_adversarial_eval_suite_covers_six_risks(self):
        data = json.loads((ROOT / "skills/product-fidelity-compositor/evals/cases.json").read_text(encoding="utf-8"))
        self.assertEqual(data["skill"], "product-fidelity-compositor")
        self.assertGreaterEqual(len(data["cases"]), 6)
        ids = [case["id"] for case in data["cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        for case in data["cases"]:
            self.assertTrue(case["expected"])
            self.assertTrue(case["critical_failures"])


if __name__ == "__main__":
    unittest.main()
