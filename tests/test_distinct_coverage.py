"""Regression checks for the proposed Gate 3C measure."""

import json
import unittest
from pathlib import Path

from research_pipeline.calibration.allocate import assess
from test_calibration import metrics, packet, recipe, retail, roster

CALIBRATION = Path(__file__).resolve().parents[1] / "research_pipeline/calibration"


class DistinctCoverageTests(unittest.TestCase):
    def test_repeat_capacity_only_survives_where_needed_for_one_legal_roster(self):
        case = packet(
            {"mixed": roster({"alpha": 1, "beta": 1}), "duplicate": roster({"alpha": 2})},
            {"kit": retail({"body": 2})}, [recipe("alpha", "body"), recipe("beta", "body")],
        )
        case["competitive"] = {"review": "pending", "targets": [
            {"kind": "variants", "variants": {"alpha": 2}, "grade": "E1"},
        ]}
        primary = assess(case, measure="distinct")["pathways"]["official"]
        self.assertEqual((1, 1, 2, 2), metrics(primary["structural"]))
        self.assertEqual({"alpha": 2}, primary["competitive_target"])
        self.assertEqual("pending", primary["competitive_review"])
        self.assertEqual(2, primary["competitive"]["mF"])
        exhaustive = assess(case)["pathways"]["official"]["structural"]
        self.assertEqual((1, 2, 2, 3), metrics(exhaustive))

    def test_retail_and_model_minima_can_have_different_legal_witnesses(self):
        case = packet(
            {"many": roster({"alpha": 3}), "few": roster({"beta": 1})},
            {"starter": retail({"body-a": 3}), "body": retail({"body-b": 1}),
             "connector": retail({"part": 1})},
            [recipe("alpha", "body-a"), recipe("beta", "body-b", part=1)],
        )
        result = assess(case, measure="distinct")["pathways"]["official"]["structural"]
        self.assertEqual((1, 3, 1, 2), metrics(result))
        self.assertEqual("many", result["legal_retail_witness"]["roster_id"])
        self.assertEqual("few", result["legal_model_witness"]["roster_id"])

    def test_all_seven_cases_compare_without_promoting_any_evidence(self):
        cases = {
            "deathwatch": ((1, 3, 5, 11), (1, 3, 5, 11)),
            "chaos-cult": ((3, 3, 22, 22), (3, 3, 22, 22)),
            "tempestus-aquilons": ((1, 3, 11, 15), (1, 3, 11, 21)),
            "ratlings": ((1, 4, 11, 17), (1, 7, 11, 36)),
            "vespid-stingwings": ((1, 1, 11, 11), (1, 2, 11, 15)),
            "exodite-dragon-masters": (None, None),
            "blades-of-khaine": (None, None),
        }
        for team, comparisons in cases.items():
            folder = "gate3c" if team == "vespid-stingwings" else "packets"
            case = json.loads((CALIBRATION / folder / f"{team}.json").read_bytes())
            guarded = assess(case, measure="distinct")
            self.assertEqual("insufficient_evidence", guarded["status"])
            self.assertIsNone(guarded["tier"])
            for method, expected in zip(("distinct", "exhaustive"), comparisons):
                with self.subTest(team=team, method=method):
                    result = assess(case, conditional=True, measure=method)
                    self.assertIsNone(result["tier"])
                    if expected is None:
                        self.assertIsNone(result["structural"])
                    else:
                        data = result["pathways"]["permanent"]
                        self.assertEqual(expected, metrics(data["structural"]))
                        self.assertIsNone(data["competitive"])
