import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]

class ProductTruthValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads((ROOT / "schemas/product-truth.schema.json").read_text(encoding="utf-8"))
        cls.fixture = json.loads((ROOT / "examples/olimp-rocky-creatine/product-truth.json").read_text(encoding="utf-8"))
        cls.validator = Draft202012Validator(cls.schema)

    def test_fixture_matches_json_schema(self):
        errors = sorted(self.validator.iter_errors(self.fixture), key=lambda e: list(e.path))
        self.assertEqual([], [f"{list(e.path)}: {e.message}" for e in errors])

    def test_every_fact_has_source_and_explicit_status(self):
        for fact in self.fixture["facts"]:
            self.assertIn(fact["status"], {"verified", "source_reported", "inferred", "unknown"})
            self.assertTrue(fact["source"])

    def test_front_label_claims_are_not_upgraded_to_independent_verification(self):
        for fact in self.fixture["facts"]:
            self.assertEqual(fact["status"], "source_reported")

    def test_guaranteed_muscle_gain_is_blocked(self):
        claim = next(c for c in self.fixture["claims"] if "guaranteed muscle gain" in c["claim"].lower())
        self.assertEqual(claim["status"], "blocked")

    def test_unverified_serving_and_usage_details_remain_unknown(self):
        unknown_text = " ".join(self.fixture["unknowns"]).lower()
        self.assertIn("serving size", unknown_text)
        self.assertIn("directions for use", unknown_text)

    def test_schema_rejects_missing_fact_source(self):
        invalid = json.loads(json.dumps(self.fixture))
        invalid["facts"][0].pop("source")
        self.assertTrue(list(self.validator.iter_errors(invalid)))

    def test_schema_rejects_unknown_status(self):
        invalid = json.loads(json.dumps(self.fixture))
        invalid["facts"][0]["status"] = "probably_true"
        self.assertTrue(list(self.validator.iter_errors(invalid)))

if __name__ == "__main__":
    unittest.main()
