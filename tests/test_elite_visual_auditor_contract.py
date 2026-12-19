import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class EliteVisualAuditorContracts(unittest.TestCase):
    def test_skill_enforces_evidence_based_hard_fail_audit(self):
        skill = (ROOT / "skills/elite-visual-auditor/SKILL.md").read_text(encoding="utf-8").lower()
        for phrase in [
            "hard fail", "regardless of score", "thumbnail", "100% zoom",
            "root cause", "correction", "evidence", "release decision",
            "prompt adherence", "affordance plausibility", "interaction scenes"
        ]:
            self.assertIn(phrase, skill)

    def test_adversarial_eval_suite_covers_six_risks(self):
        data = json.loads((ROOT / "skills/elite-visual-auditor/evals/cases.json").read_text(encoding="utf-8"))
        self.assertEqual(data["skill"], "elite-visual-auditor")
        self.assertGreaterEqual(len(data["cases"]), 6)
        ids = [case["id"] for case in data["cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        for case in data["cases"]:
            self.assertTrue(case["expected"])
            self.assertTrue(case["critical_failures"])

    def test_quality_report_schema_requires_auditable_release_metadata(self):
        schema = json.loads((ROOT / "schemas/quality-report.schema.json").read_text(encoding="utf-8"))
        required = set(schema["required"])
        self.assertTrue({"reviewer", "version", "limitations", "release_decision"} <= required)
        self.assertIn("release_decision", schema["properties"])
        self.assertIn("reviewer", schema["properties"])
        Draft202012Validator.check_schema(schema)

    def test_quality_report_rejects_pass_with_hard_failures(self):
        schema = json.loads((ROOT / "schemas/quality-report.schema.json").read_text(encoding="utf-8"))
        report = {
            "asset_id": "slide-01",
            "score": 97,
            "passed": True,
            "hard_failures": ["altered product label"],
            "dimensions": [],
            "corrections": [],
            "reviewer": "qa",
            "version": "1.0",
            "limitations": [],
            "release_decision": "PASS"
        }
        errors = list(Draft202012Validator(schema).iter_errors(report))
        self.assertTrue(errors, "Schema must reject a PASS report containing hard failures")


if __name__ == "__main__":
    unittest.main()
