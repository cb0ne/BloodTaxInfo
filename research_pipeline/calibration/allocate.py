"""Finite, exact allocation over an explicitly scoped calibration packet."""

import argparse
import json
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path

VERSION = "1.1.0"
SUPPORTED_VERSIONS = {"1.0.0", VERSION}
REQUIRED_EVIDENCE = ("rules", "legal_rosters", "retail_scope", "build_groups", "search_bounds")


def positive_counts(counts, known, label):
    for key, count in counts.items():
        if key not in known or type(count) is not int or count < 1:
            raise ValueError(f"Invalid {label} entry {key}: {count!r}")


def material_counts(roster, variants):
    positive_counts(roster["operatives"], variants, "operative")
    positive_counts(roster.get("auxiliaries", {}), variants, "auxiliary")
    for key in roster["operatives"]:
        if variants[key]["kind"] != "operative":
            raise ValueError(f"Expected operative variant: {key}")
    for key in roster.get("auxiliaries", {}):
        if variants[key]["kind"] != "auxiliary":
            raise ValueError(f"Expected auxiliary variant: {key}")
    return Counter(roster["operatives"]) + Counter(roster.get("auxiliaries", {}))


def maxima(vectors):
    demand = Counter()
    for vector in vectors:
        demand |= vector
    return demand


def allocation(inventory, supplies, recipes):
    """Find an integer recipe assignment or return None after exhausting the alternatives."""
    resources = sorted(supplies.keys() | {key for options in recipes.values() for r in options
                                          for key in r["consumes"]})
    tasks = tuple(sorted(inventory.elements(), key=lambda key: (len(recipes.get(key, [])), key)))

    @lru_cache(maxsize=None)
    def search(index, left):
        if index == len(tasks):
            return ()
        for recipe in recipes.get(tasks[index], []):
            remaining = tuple(value - recipe["consumes"].get(key, 0)
                              for key, value in zip(resources, left))
            if min(remaining, default=0) >= 0:
                rest = search(index + 1, remaining)
                if rest is not None:
                    return (recipe["id"],) + rest
        return None

    chosen = search(0, tuple(supplies[key] for key in resources))
    return None if chosen is None else dict(sorted(Counter(chosen).items()))


def baskets(products):
    skus = sorted(products)
    for quantities in product(*(range(products[sku]["max_units"] + 1) for sku in skus)):
        basket = Counter({sku: qty for sku, qty in zip(skus, quantities) if qty})
        if any(basket[required] < count for sku in basket
               for required, count in products[sku].get("requires", {}).items()):
            continue
        supplies = Counter()
        for sku, qty in basket.items():
            for key, amount in products[sku]["provides"].items():
                supplies[key] += qty * amount
        yield basket, supplies


def witness(basket, inventory, built, products, body_resources, roster_id=None):
    purchased = sum(qty * sum(products[sku]["provides"].get(body, 0) for body in body_resources)
                    for sku, qty in basket.items())
    return {"basket": dict(basket), "inventory": dict(inventory), "recipe_counts": built,
            "roster_id": roster_id, "purchased_bodies": purchased,
            "surplus_purchased_bodies": purchased - sum(inventory.values())}


def optimize(demand, rosters, stock, recipes, products, body_resources, *, limit_to_target=False):
    baselines = []
    for basket, supplies in stock:
        for roster_id, roster in rosters.items():
            built = allocation(roster, supplies, recipes)
            if built is not None:
                baselines.append((basket, roster, built, roster_id))
    if not baselines:
        return {"status": "infeasible_within_scope", "reason": "No legal baseline in the declared search."}
    baseline_units = min(sum(basket.values()) for basket, *_ in baselines)
    minimum_baselines = [row for row in baselines if sum(row[0].values()) == baseline_units]
    baseline_models = min(sum(row[1].values()) for row in minimum_baselines)
    full = []
    extensions = {}
    for basket, supplies in stock:
        for roster_id, roster in (rosters.items() if limit_to_target else [(None, Counter())]):
            inventory = demand | roster
            built = allocation(inventory, supplies, recipes)
            if built is None:
                continue
            choice = witness(basket, inventory, built, products, body_resources, roster_id)
            full.append(choice)
            for baseline, models, baseline_built, baseline_id in minimum_baselines:
                if baseline <= basket and (not limit_to_target or roster_id == baseline_id):
                    key = tuple(baseline.items())
                    candidate = (choice, witness(baseline, models, baseline_built, products, body_resources, baseline_id))
                    old = extensions.get(key)
                    if old is None or full_key(choice) < full_key(old[0]):
                        extensions[key] = candidate
    if not extensions:
        return {"status": "infeasible_within_scope", "reason": "No full inventory extends a minimum legal basket.",
                "B": baseline_units, "m0": baseline_models,
                "nonnested_units": min((sum(item["basket"].values()) for item in full), default=None)}
    chosen, baseline = min(extensions.values(), key=lambda pair: full_key(pair[0]))
    units, models = full_key(chosen)[:2]
    if all(item.get("msrp_cents") is not None for item in products.values()):
        def price(item):
            return sum(products[sku]["msrp_cents"] * qty for sku, qty in item["basket"].items())

        cheapest = min(full, key=lambda item: (price(item), full_key(item)))
        msrp = {"cents": price(cheapest), "basket": cheapest["basket"]}
    else:
        msrp = None
    return {
        "status": "solved", "B": baseline_units, "F": units, "delta_units": units - baseline_units,
        "m0": baseline_models, "mF": models, "delta_models": models - baseline_models,
        "baseline": baseline, "full": chosen,
        "nonnested_units": min(sum(item["basket"].values()) for item in full),
        "baseline_sensitivity": [
            {"basket": dict(key), "extension_units": full_key(extensions[key][0])[0] if key in extensions else None}
            for key in sorted({tuple(row[0].items()) for row in minimum_baselines})
        ],
        "least_msrp_nonnested": msrp,
    }


def full_key(item):
    return sum(item["basket"].values()), sum(item["inventory"].values()), tuple(item["basket"].items())


def distinct_inventory(demand, roster):
    """Add one of each supported material configuration to a legal inventory."""
    return Counter(dict.fromkeys(demand, 1)) | roster


def minimum_witness(inventories, stock, recipes, products, body_resources):
    """Return independent retail and built-model minima with their own witnesses."""
    retail = models = None
    for basket, supplies in sorted(stock, key=lambda row: sum(row[0].values())):
        units = sum(basket.values())
        for roster_id, inventory in inventories:
            count = sum(inventory.values())
            if retail is not None and (units, count) >= full_key(retail)[:2] and (
                count, units
            ) >= full_key(models)[:2][::-1]:
                continue
            built = allocation(inventory, supplies, recipes)
            if built is None:
                continue
            candidate = witness(basket, inventory, built, products, body_resources, roster_id)
            if retail is None or (units, count) < full_key(retail)[:2]:
                retail = candidate
            if models is None or (count, units) < full_key(models)[:2][::-1]:
                models = candidate
    return retail, models


def optimize_distinct(demand, rosters, stock, recipes, products, body_resources):
    legal_retail, legal_models = minimum_witness(
        rosters.items(), stock, recipes, products, body_resources
    )
    covered = [(key, distinct_inventory(demand, roster)) for key, roster in rosters.items()]
    distinct_retail, distinct_models = minimum_witness(
        covered, stock, recipes, products, body_resources
    )
    legal_units = sum(legal_retail["basket"].values()) if legal_retail else None
    legal_count = sum(legal_models["inventory"].values()) if legal_models else None
    covered_units = sum(distinct_retail["basket"].values()) if distinct_retail else None
    covered_count = sum(distinct_models["inventory"].values()) if distinct_models else None
    return {
        "status": "solved" if distinct_retail else "infeasible_within_scope",
        "B": legal_units, "F": covered_units, "m0": legal_count, "mF": covered_count,
        "delta_units": covered_units - legal_units if covered_units is not None else None,
        "delta_models": covered_count - legal_count if covered_count is not None else None,
        "legal_retail_witness": legal_retail, "legal_model_witness": legal_models,
        "distinct_retail_witness": distinct_retail, "distinct_model_witness": distinct_models,
    }


def assess(packet, *, conditional=False, measure="exhaustive"):
    if measure not in {"exhaustive", "distinct"}:
        raise ValueError("Unknown structural measure")
    if packet["schema_version"] not in SUPPORTED_VERSIONS:
        raise ValueError("Unsupported calibration schema version")
    status = packet["evidence_status"]
    missing = [key for key in REQUIRED_EVIDENCE if not packet["evidence"].get(key)]
    declared_demand = packet.get("demand_maxima")
    if declared_demand is not None:
        positive_counts(declared_demand, packet["variants"], "structural demand")
    if status == "verified" and packet.get("unresolved_recipes"):
        missing.append("unresolved_recipes")
    if status == "insufficient" or ((missing or status == "conditional") and not
                                     (conditional and status == "conditional")):
        return {"status": "insufficient_evidence", "missing": missing,
                "structural": None, "structural_target": (
                    dict.fromkeys(declared_demand, 1)
                    if measure == "distinct" and declared_demand is not None else declared_demand
                ), "competitive": None, "tier": None}

    variants, products = packet["variants"], packet["products"]
    resources = set(packet["resources"])
    body_resources = {key for key, kind in packet["resources"].items() if kind == "body"}
    if not packet["bounds_basis"]:
        raise ValueError("Give the rationale for finite search bounds")
    for sku, item in products.items():
        positive_counts(item["provides"], resources, "product resource")
        positive_counts(item.get("requires", {}), products, "product dependency")
        if sku in item.get("requires", {}) or type(item["max_units"]) is not int or item["max_units"] < 1:
            raise ValueError(f"Invalid product or bound: {sku}")
    rosters = {key: material_counts(row, variants) for key, row in packet["rosters"].items()}
    if not rosters or any(not roster for roster in rosters.values()):
        raise ValueError("An allocation requires at least one nonempty legal roster")

    structural_demand = maxima(rosters.values())
    if declared_demand is not None and declared_demand != dict(structural_demand):
        if status != "conditional" or not packet.get("baseline_proof") or packet["evidence"]["legal_rosters"]:
            raise ValueError("Declared demand differs from independently enumerated rosters")
        structural_demand = Counter(declared_demand)

    if measure == "distinct" and packet.get("baseline_proof"):
        distinct_floor = Counter(dict.fromkeys(structural_demand, 1))
        if not any(roster <= distinct_floor for roster in rosters.values()):
            raise ValueError("A partial roster proof needs a legal witness within the distinct floor")

    competitive = packet["competitive"]
    target_vectors = []
    for entry in competitive["targets"]:
        if entry["grade"] not in {"E1", "E2", "E3"}:
            continue
        if entry["kind"] == "roster":
            target_vectors.append(rosters[entry["roster_id"]])
        else:
            counts = entry["variants"]
            positive_counts(counts, variants, "competitive variant")
            if not any(Counter(counts) <= roster for roster in rosters.values()):
                raise ValueError("A competitive variant demand exceeds every legal roster")
            target_vectors.append(Counter(counts))

    results = {}
    for path, pathway in packet["pathways"].items():
        if measure == "distinct" and pathway["kind"] != "primary":
            continue
        mode = pathway.get("assembly_mode", "permanent" if pathway["kind"] == "primary" else "unofficial")
        if mode != "permanent" and pathway["kind"] == "primary":
            raise ValueError("The primary pathway must use permanent assembly")
        roles = {"primary"} if pathway["kind"] == "primary" else {"primary", "sensitivity"}
        eligible = {sku: item for sku, item in products.items() if item.get("acquisition_role", "primary") in roles}
        if mode == "manufacturer_reversible":
            results[path] = {"pathway_kind": pathway["kind"], "assembly_mode": mode,
                             "structural": None, "competitive": None,
                             "reason": "One-body reusable assemblies require a coverage model."}
            continue
        stock = list(baskets(eligible))
        recipes = {}
        recipe_ids = set()
        for recipe in pathway["recipes"]:
            if recipe["variant"] not in variants:
                raise ValueError(f"Unknown recipe variant {recipe['variant']}")
            positive_counts(recipe["consumes"], resources, "recipe resource")
            if recipe["id"] in recipe_ids or sum(recipe["consumes"].get(key, 0) for key in body_resources) != 1:
                raise ValueError(f"Expected a unique recipe using one body: {recipe['id']}")
            recipe_ids.add(recipe["id"])
            if pathway["kind"] == "primary" and recipe["operation"] not in {"M0", "M1"}:
                raise ValueError("Primary recipes require M0 or documented official M1")
            recipes.setdefault(recipe["variant"], []).append(recipe)
        solver = optimize_distinct if measure == "distinct" else optimize
        structural = solver(structural_demand, rosters, stock, recipes, eligible, body_resources)
        results[path] = {
            "pathway_kind": pathway["kind"], "assembly_mode": mode,
            "feasibility": (("verified_feasible" if structural["status"] == "solved" else "proven_infeasible_within_scope")
                            if status == "verified" else "conditional"), "acceptance": pathway.get("acceptance", "unknown"),
            "structural_target": dict(structural_demand), "structural": structural,
            "competitive_target": dict(maxima(target_vectors)) if competitive["review"] == "complete" and not packet.get("baseline_proof") else None,
            "competitive": optimize(maxima(target_vectors), rosters, stock, recipes, eligible, body_resources, limit_to_target=True)
            if competitive["review"] == "complete" and not packet.get("baseline_proof") else None,
        }
        if measure == "distinct":
            results[path]["structural_target"] = dict.fromkeys(structural_demand, 1)
            if target_vectors:
                target = maxima(target_vectors)
                results[path]["competitive_target"] = dict(target)
                results[path]["competitive_review"] = competitive["review"]
                if competitive["review"] != "complete" and not packet.get("baseline_proof"):
                    results[path]["competitive"] = optimize(
                        target, rosters, stock, recipes, eligible, body_resources, limit_to_target=True
                    )
        if (measure == "exhaustive" and status == "verified" and pathway["kind"] == "primary"
                and structural["status"] == "solved"):
            results[path]["calibration_tier_candidate"] = structural_tier(structural)
    return {"status": status, "missing": missing, "pathways": results, "tier": None}


def structural_tier(result):
    extra_packs = result["delta_units"]
    if extra_packs == 0:
        return "A" if result["delta_models"] > 0 else "S"
    return {1: "B", 2: "C"}.get(extra_packs, "D")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("--conditional", action="store_true", help="Run declared hypotheses without assigning a tier")
    parser.add_argument("--measure", choices=("distinct", "exhaustive"), default="distinct")
    args = parser.parse_args()
    packet = json.loads(args.packet.read_text(encoding="utf-8"))
    result = assess(packet, conditional=args.conditional, measure=args.measure)
    print(json.dumps({
        "schema_version": packet["schema_version"], "packet_revision": packet["packet_revision"],
        "team_id": packet["team_id"], "measure": args.measure, **result,
    }, indent=2))


if __name__ == "__main__":
    main()
