import json
from pathlib import Path
import unittest

from prioritize import plan


class PrioritizationTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads(Path("examples/catalog.json").read_text())
        self.proposal = json.loads(Path("examples/proposal.json").read_text())

    def test_seven_minutes(self):
        report = plan(self.catalog, 7, self.proposal)
        self.assertEqual(report, json.loads(Path("examples/result.json").read_text()))
        self.assertEqual(report["optimal"]["points"], 63)
        self.assertEqual(report["gap_points"], 10)

    def test_overlap_only_counted_once(self):
        proposal = {"tests": ["receipt", "reconcile"]}
        self.assertEqual(plan(self.catalog, 5, proposal)["proposal"]["points"], 41)

    def test_proposal_cannot_change_weights_or_invent_ids(self):
        for value in ({"risks": {}}, {"tests": ["fake"]}, {"tests": ["retry", "retry"]}):
            with self.assertRaises(ValueError):
                plan(self.catalog, 7, value)

    def test_over_budget_proposal(self):
        result = plan(self.catalog, 1, self.proposal)
        self.assertIsNone(result["gap_points"])
        self.assertFalse(result["proposal"]["within_budget"])

    def test_budget_monotonicity(self):
        points = [plan(self.catalog, k)["optimal"]["points"] for k in range(1, 16)]
        self.assertEqual(points, sorted(points))
        self.assertEqual(points[-1], 78)

    def test_ties_and_empty_selection(self):
        item = {"minutes": 2, "covers": ["risk"]}
        catalog = {"risks": {"risk": 1}, "tests": {"b": item, "a": item}}
        self.assertEqual(plan(catalog, 1)["optimal"]["tests"], [])
        self.assertEqual(plan(catalog, 2)["optimal"]["tests"], ["a"])

    def test_limit_and_bad_weight(self):
        self.catalog["risks"]["overdraft"] = True
        with self.assertRaises(ValueError):
            plan(self.catalog, 3)
        self.catalog["risks"]["overdraft"] = 4
        self.catalog["tests"] = {str(i): self.catalog["tests"]["retry"] for i in range(19)}
        with self.assertRaises(ValueError):
            plan(self.catalog, 3)
