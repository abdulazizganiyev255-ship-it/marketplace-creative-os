import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class MarketplaceCreativeOSContracts(unittest.TestCase):
    def test_six_skill_files_exist_with_valid_frontmatter(self):
        names = [
            "product-researcher",
            "marketplace-marketing-strategist",
            "creative-director",
            "image-generation-engineer",
            "product-fidelity-compositor",
            "elite-visual-auditor",
        ]
        for name in names:
            path = ROOT / "skills" / name / "SKILL.md"
            self.assertTrue(path.is_file(), f"Missing skill: {name}")
            content = path.read_text(encoding="utf-8")
            self.assertTrue(content.startswith("---\n"))
            frontmatter = content.split("---", 2)[1]
            self.assertIn(f"name: {name}", frontmatter)
            self.assertIn("description:", frontmatter)

    def test_product_researcher_has_evidence_and_supplement_safeguards(self):
        content = (ROOT / "skills/product-researcher/SKILL.md").read_text(encoding="utf-8").lower()
        for term in ["verified", "source_reported", "inferred", "unknown", "serving size", "supplement"]:
            self.assertIn(term, content)

    def test_eval_suite_has_six_unique_adversarial_cases(self):
        data = json.loads((ROOT / "skills/product-researcher/evals/cases.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(data["cases"]), 6)
        ids = [c["id"] for c in data["cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        for case in data["cases"]:
            self.assertTrue(case["expected"])
            self.assertTrue(case["critical_failures"])

    def test_product_fixture_marks_visible_claims_source_reported(self):
        data = json.loads((ROOT / "examples/olimp-rocky-creatine/product-truth.json").read_text(encoding="utf-8"))
        self.assertIn("serving size and serving basis", " ".join(data["unknowns"]).lower())
        for fact in data["facts"]:
            self.assertEqual(fact["status"], "source_reported")

    def test_required_documentation_exists(self):
        for path in ["AGENTS.md","docs/DESIGN_SPEC.md","docs/IMPLEMENTATION_PLAN.md","docs/QUALITY_GATES.md","docs/TEST_FIRST_PROTOCOL.md"]:
            self.assertTrue((ROOT / path).is_file(), path)

if __name__ == "__main__":
    unittest.main()
