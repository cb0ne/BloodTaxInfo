"""Synthetic allocation regressions for the Gate 3 prototype."""

import unittest

from research_pipeline.calibration.allocate import assess


def retail(provides, max_units=3, requires=None):
    return {"provides": provides, "requires": requires or {}, "max_units": max_units}


def recipe(variant, body, **components):
    return {"id": f"{variant}-{body}", "variant": variant, "operation": "M0",
            "consumes": {body: 1, **components}}


def roster(operatives, auxiliaries=None, informational=()):
    return {"operatives": operatives, "auxiliaries": auxiliaries or {},
            "informational": list(informational)}


def packet(rosters, products, recipes, *, auxiliary=()):
    variants = {r["variant"]: {"kind": "auxiliary" if r["variant"] in auxiliary else "operative"}
                for r in recipes}
    resources = {key: "body" if key.startswith("body") else "component"
                 for item in recipes for key in item["consumes"]}
    return {
        "schema_version": "1.0.0", "evidence_status": "synthetic",
        "evidence": dict.fromkeys(("rules", "legal_rosters", "retail_scope", "build_groups", "search_bounds"), True),
        "bounds_basis": "Test instance is exhaustively bounded.",
        "variants": variants, "resources": resources, "products": products, "rosters": rosters,
        "pathways": {"official": {"kind": "primary", "recipes": recipes}},
        "competitive": {"review": "pending", "targets": []},
    }


def structural(case):
    result = assess(case)["pathways"]["official"]
    return result["structural_target"], result["structural"]


def metrics(result):
    return tuple(result[key] for key in ("B", "F", "m0", "mF"))


class AllocationTests(unittest.TestCase):
    def test_fixed_loadout_includes_auxiliary_and_excludes_informational_choices(self):
        recipes = [recipe("operative", "body"), recipe("drone", "body")]
        case = packet(
            {"a": roster({"operative": 1}, {"drone": 1}, ["strategy-a"]),
             "b": roster({"operative": 1}, {"drone": 1}, ["strategy-b"])},
            {"kit": retail({"body": 2})}, recipes, auxiliary={"drone"},
        )
        target, result = structural(case)
        self.assertEqual({"operative": 1, "drone": 1}, target)
        self.assertEqual((1, 1, 2, 2), metrics(result))

    def test_multi_kit_baseline_and_bundle_dependency(self):
        case = packet(
            {"legal": roster({"operative": 1, "specialist": 1})},
            {"base": retail({"body-main": 2}),
             "standalone": retail({"addon": 1}, requires={"base": 1}),
             "bundle": retail({"addon": 2, "body-main": 2}, requires={"standalone": 1})},
            [recipe("operative", "body-main"), recipe("specialist", "body-main", addon=1)],
        )
        _, result = structural(case)
        self.assertEqual((2, 2, 2, 2), metrics(result))
        self.assertEqual({"base": 1, "standalone": 1}, result["baseline"]["basket"])
        self.assertIsNone(result["least_msrp_nonnested"])

    def test_surplus_body_allows_extra_build_without_extra_purchase(self):
        case = packet(
            {"standard": roster({"operative": 1}), "option": roster({"specialist": 1})},
            {"kit": retail({"body": 2})},
            [recipe("operative", "body"), recipe("specialist", "body")],
        )
        _, result = structural(case)
        self.assertEqual((1, 1, 1, 2), metrics(result))

    def test_exclusive_specialist_consumes_shared_component_and_repeats_sku(self):
        case = packet(
            {"a": roster({"alpha": 1}), "b": roster({"beta": 1})},
            {"kit": retail({"body": 3, "insert": 1})},
            [recipe("alpha", "body", insert=1), recipe("beta", "body", insert=1)],
        )
        _, result = structural(case)
        self.assertEqual((1, 2, 1, 2), metrics(result))
        self.assertEqual({"kit": 2}, result["full"]["basket"])

    def test_duplicate_selection_uses_max_and_competitive_targets_independent(self):
        case = packet(
            {"mixed": roster({"alpha": 1, "beta": 1}), "duplicate": roster({"alpha": 2})},
            {"kit": retail({"body": 2})}, [recipe("alpha", "body"), recipe("beta", "body")],
        )
        case["competitive"] = {"review": "complete", "targets": [
            {"kind": "variants", "variants": {"alpha": 1}, "grade": "E3"},
            {"kind": "variants", "variants": {"beta": 1}, "grade": "E4"},
        ]}
        result = assess(case)["pathways"]["official"]
        self.assertEqual({"alpha": 2, "beta": 1}, result["structural_target"])
        self.assertEqual({"alpha": 1}, result["competitive_target"])
        self.assertEqual((1, 2, 2, 3), metrics(result["structural"]))
        self.assertEqual((1, 1, 2, 2), metrics(result["competitive"]))

    def test_joint_baseline_extension_and_separate_nonnested_price(self):
        items = {
            "left": retail({"body-left": 1}),
            "right": retail({"body-right": 1}),
            "complete": retail({"body-right": 2}),
        }
        for sku, cents in (("left", 100), ("right", 200), ("complete", 300)):
            items[sku]["msrp_cents"] = cents
        case = packet(
            {"a": roster({"alpha": 1}), "b": roster({"beta": 1})}, items,
            [recipe("alpha", "body-left"), recipe("alpha", "body-right"), recipe("beta", "body-right")],
        )
        _, result = structural(case)
        self.assertEqual({"complete": 1}, result["baseline"]["basket"])
        self.assertEqual(2, next(row["extension_units"] for row in result["baseline_sensitivity"]
                                 if row["basket"] == {"left": 1}))
        self.assertEqual({"cents": 300, "basket": {"complete": 1}}, result["least_msrp_nonnested"])

    def test_nonnested_optimum_can_use_fewer_packs(self):
        case = packet(
            {"alpha-pair": roster({"alpha": 2}), "beta-pair": roster({"beta": 2})},
            {"starter": retail({"body-starter": 2}), "bodies": retail({"body-shared": 4}),
             "parts": retail({"connector": 4})},
            [recipe("alpha", "body-starter"), recipe("alpha", "body-shared", connector=1),
             recipe("beta", "body-shared", connector=1)],
        )
        _, result = structural(case)
        self.assertEqual((1, 3, 2, 4), metrics(result))
        self.assertEqual(2, result["nonnested_units"])
        self.assertEqual({"starter": 1}, result["baseline"]["basket"])
        self.assertEqual({"starter": 1, "parts": 1, "bodies": 1}, result["full"]["basket"])

    def test_alternative_recipes_do_not_relax_primary_pathway(self):
        case = packet(
            {"a": roster({"alpha": 1}), "b": roster({"beta": 1})},
            {"kit": retail({"body": 2, "insert": 1})},
            [recipe("alpha", "body", insert=1), recipe("beta", "body", insert=1)],
        )
        case["pathways"]["substitute"] = {"kind": "alternative", "recipes": [
            recipe("alpha", "body", insert=1), {**recipe("beta", "body"), "operation": "M3"},
        ]}
        result = assess(case)["pathways"]
        self.assertEqual(2, result["official"]["structural"]["F"])
        self.assertEqual(1, result["substitute"]["structural"]["F"])

    def test_unknown_and_infeasible_are_distinct(self):
        case = packet(
            {"a": roster({"alpha": 2})}, {"kit": retail({"body": 1}, max_units=1)},
            [recipe("alpha", "body")],
        )
        self.assertEqual("infeasible_within_scope", structural(case)[1]["status"])
        case["evidence"]["build_groups"] = False
        result = assess(case)
        self.assertEqual("insufficient_evidence", result["status"])
        self.assertIsNone(result["structural"])
        self.assertIsNone(result["tier"])
