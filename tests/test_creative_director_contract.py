import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class CreativeDirectorContracts(unittest.TestCase):
    def test_creative_director_skill_has_non_negotiable_design_controls(self):
        text = (ROOT / "skills/creative-director/SKILL.md").read_text(encoding="utf-8").lower()
        for phrase in [
            "style lock", "reference analysis", "do not copy", "product fidelity",
            "mobile-first", "visual hierarchy", "negative prompt", "safe margins",
            "effects budget", "one dominant message", "original packaging",
            "production route", "not assessed", "marketplace-specific"
        ]:
            self.assertIn(phrase, text)

    def test_creative_director_eval_suite_covers_nine_risks(self):
        data = json.loads((ROOT / "skills/creative-director/evals/cases.json").read_text(encoding="utf-8"))
        self.assertEqual(data["skill"], "creative-director")
        self.assertGreaterEqual(len(data["cases"]), 9)
        ids = [case["id"] for case in data["cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        for case in data["cases"]:
            self.assertTrue(case["expected"])
            self.assertTrue(case["critical_failures"])

if __name__ == "__main__":
    unittest.main()
