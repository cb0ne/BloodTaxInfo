"""Regression checks for transcribed Gate 3 evidence and scope gates."""

import json
import unittest
from collections import Counter
from itertools import combinations
from pathlib import Path

from research_pipeline.calibration.allocate import assess, structural_tier


PACKETS = Path(__file__).resolve().parents[1] / "research_pipeline/calibration/packets"


def packet(team):
    return json.loads((PACKETS / f"{team}.json").read_bytes())


class EvidenceTests(unittest.TestCase):
    def test_deathwatch_legal_rosters_match_independent_enumeration(self):
        case = packet("deathwatch")
        gravis = {"horde-slayer", "bombard", "breacher"}
        expected = {frozenset(group) for group in combinations(case["variants"], 5)
                    if len(gravis.intersection(group)) <= 1}
        actual = [frozenset(row["operatives"]) for row in case["rosters"].values()]
        self.assertEqual(266, len(actual))
        self.assertEqual(expected, set(actual))

    def test_all_packets_preserve_rules_demand_without_a_final_tier(self):
        expected = {"deathwatch": 11, "chaos-cult": 22, "exodite-dragon-masters": 5,
                    "tempestus-aquilons": 21, "ratlings": 36, "blades-of-khaine": 35}
        for team, demand in expected.items():
            with self.subTest(team=team):
                case = packet(team)
                result = assess(case)
                self.assertEqual("insufficient_evidence", result["status"])
                self.assertIsNone(result["tier"])
                self.assertIsNone(result["competitive"])
                self.assertEqual(demand, sum(result["structural_target"].values()))
                self.assertEqual("pending", case["competitive"]["review"])

    def test_conditional_witnesses_and_surplus(self):
        expected = {
            "deathwatch": (1, 3, 5, 11, 4),
            "chaos-cult": (3, 3, 22, 22, 1),
            "tempestus-aquilons": (1, 3, 11, 21, 12),
            "ratlings": (1, 7, 11, 36, 1),
        }
        for team, metrics in expected.items():
            with self.subTest(team=team):
                outcome = assess(packet(team), conditional=True)
                pathway = outcome["pathways"]["permanent"]
                self.assertEqual("conditional", pathway["feasibility"])
                result = pathway["structural"]
                self.assertEqual(metrics, (*[result[k] for k in ("B", "F", "m0", "mF")],
                                           result["full"]["surplus_purchased_bodies"]))
                self.assertIsNone(pathway["competitive"])
                self.assertIsNone(outcome["tier"])

    def test_committed_witnesses_replay_against_packet_resources(self):
        published = json.loads((PACKETS.parent / "conditional-witnesses-v1.1.json").read_bytes())
        for team, pathway in published.items():
            with self.subTest(team=team):
                case = packet(team)
                self.assertEqual(pathway, assess(case, conditional=True)["pathways"]["permanent"])
                recipes = {r["id"]: r for r in case["pathways"]["permanent"]["recipes"]}
                for phase in ("baseline", "full"):
                    row = pathway["structural"][phase]
                    supplies, consumed, inventory = Counter(), Counter(), Counter()
                    for sku, count in row["basket"].items():
                        for part, units in case["products"][sku]["provides"].items():
                            supplies[part] += count * units
                    for recipe_id, count in row["recipe_counts"].items():
                        recipe = recipes[recipe_id]
                        inventory[recipe["variant"]] += count
                        for part, units in recipe["consumes"].items():
                            consumed[part] += count * units
                    self.assertLessEqual(consumed, supplies)
                    self.assertEqual(dict(inventory), row["inventory"])

    def test_verified_feasibility_does_not_depend_on_stock_price_or_competition(self):
        # Synthetic evidence promotion exercises the gate without changing the stored packet.
        case = packet("chaos-cult")
        case["evidence_status"] = "verified"
        case["evidence"]["retail_scope"] = True
        alternative = dict(case["products"]["accursed-cultists"],
                           acquisition_role="sensitivity",
                           provides={resource: count for item in case["products"].values()
                                     for resource, count in item["provides"].items()})
        case["products"]["bundle"] = alternative
        pathway = assess(case)["pathways"]["permanent"]
        self.assertEqual("verified_feasible", pathway["feasibility"])
        self.assertEqual("S", pathway["calibration_tier_candidate"])
        structural = pathway["structural"]
        self.assertEqual(3, structural["B"])
        self.assertNotIn("bundle", structural["full"]["basket"])
        self.assertIsNone(structural["least_msrp_nonnested"])
        self.assertIsNone(pathway["competitive"])
        case["products"]["dark-commune"]["acquisition_role"] = "historical"
        pathway = assess(case)["pathways"]["permanent"]
        self.assertEqual("proven_infeasible_within_scope", pathway["feasibility"])

    def test_approved_tier_thresholds(self):
        for packs, models, expected in [(0, 0, "S"), (0, 2, "A"), (1, 1, "B"), (2, 3, "C"), (3, 0, "D")]:
            self.assertEqual(expected, structural_tier({"delta_units": packs, "delta_models": models}))
