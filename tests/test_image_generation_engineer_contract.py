import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ImageGenerationEngineerContracts(unittest.TestCase):
    def test_skill_preserves_identity_and_generation_provenance(self):
        skill = (ROOT / "skills/image-generation-engineer/SKILL.md").read_text(encoding="utf-8").lower()
        for phrase in [
            "protected", "original product", "negative", "prompt version",
            "provider", "limitations", "text", "watermark", "inspect",
            "compositing", "one major variable", "sha-256", "mime",
            "idempotency", "unknown", "call budget", "api key",
            "capability registry", "approval"
        ]:
            self.assertIn(phrase, skill)

    def test_adversarial_eval_suite_covers_six_risks(self):
        data = json.loads((ROOT / "skills/image-generation-engineer/evals/cases.json").read_text(encoding="utf-8"))
        self.assertEqual(data["skill"], "image-generation-engineer")
        self.assertGreaterEqual(len(data["cases"]), 10)
        ids = [case["id"] for case in data["cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        for case in data["cases"]:
            self.assertTrue(case["expected"])
            self.assertTrue(case["critical_failures"])


if __name__ == "__main__":
    unittest.main()
