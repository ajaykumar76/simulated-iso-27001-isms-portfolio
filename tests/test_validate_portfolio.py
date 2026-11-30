"""Unit tests for the simulated ISMS portfolio validator.

These tests cover score-band boundaries, identifier integrity, and repeatable
execution against the repository's real CSV portfolio.
"""
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_portfolio.py"
SPEC = importlib.util.spec_from_file_location("validate_portfolio", SCRIPT)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class ScoreBandTests(unittest.TestCase):
    def test_band_boundaries(self):
        cases = {
            1: "Low",
            4: "Low",
            5: "Medium",
            9: "Medium",
            10: "High",
            16: "High",
            17: "Critical",
            25: "Critical",
            0: "Invalid",
            26: "Invalid",
        }
        for score, expected in cases.items():
            with self.subTest(score=score):
                self.assertEqual(validator.band(score), expected)


class IdentifierTests(unittest.TestCase):
    def setUp(self):
        validator.ERROR_COUNT = 0

    def test_unique_identifiers_do_not_create_errors(self):
        result = validator.ids(
            [{"Control ID": "A.5.1"}, {"Control ID": "A.5.2"}],
            "Control ID",
            "control IDs",
        )
        self.assertEqual(result, {"A.5.1", "A.5.2"})
        self.assertEqual(validator.ERROR_COUNT, 0)

    def test_duplicate_identifier_increments_error_count(self):
        result = validator.ids(
            [{"Risk_ID": "R001"}, {"Risk_ID": "R001"}],
            "Risk_ID",
            "risk IDs",
        )
        self.assertEqual(result, {"R001"})
        self.assertEqual(validator.ERROR_COUNT, 1)

    def test_blank_identifier_increments_error_count(self):
        result = validator.ids(
            [{"Evidence ID": "EV-001"}, {"Evidence ID": "  "}],
            "Evidence ID",
            "evidence IDs",
        )
        self.assertEqual(result, {"EV-001"})
        self.assertEqual(validator.ERROR_COUNT, 1)

    def test_duplicate_and_blank_identifiers_both_fail(self):
        validator.ids(
            [{"ID": "X"}, {"ID": "X"}, {"ID": ""}],
            "ID",
            "record IDs",
        )
        self.assertEqual(validator.ERROR_COUNT, 2)


class PortfolioRegressionTests(unittest.TestCase):
    def test_real_portfolio_passes_validation(self):
        validator.ERROR_COUNT = 0
        self.assertEqual(validator.main(), 0)

    def test_repeated_validation_does_not_retain_old_errors(self):
        validator.ERROR_COUNT = 0
        self.assertEqual(validator.main(), 0)
        self.assertEqual(validator.main(), 0)


if __name__ == "__main__":
    unittest.main()
