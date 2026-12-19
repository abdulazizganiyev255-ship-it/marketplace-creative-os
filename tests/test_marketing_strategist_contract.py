import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class MarketingStrategistEvalContracts(unittest.TestCase):
    def test_marketing_skill_has_required_guardrails(self):
        text = (ROOT / "skills/marketplace-marketing-strategist/SKILL.md").read_text(encoding="utf-8").lower()
        for phrase in ["competitor", "source-reported", "guaranteed", "buyer question", "uzbek", "fewer slides"]:
            self.assertIn(phrase, text)

    def test_marketing_eval_suite_has_six_unique_adversarial_cases(self):
        data = json.loads((ROOT / "skills/marketplace-marketing-strategist/evals/cases.json").read_text(encoding="utf-8"))
        self.assertEqual(data["skill"], "marketplace-marketing-strategist")
        self.assertGreaterEqual(len(data["cases"]), 6)
        ids = [case["id"] for case in data["cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        for case in data["cases"]:
            self.assertTrue(case["expected"])
            self.assertTrue(case["critical_failures"])

if __name__ == "__main__":
    unittest.main()
