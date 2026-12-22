"""Choose a small regression pack by exact weighted set coverage."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys


def positive(value):
    return type(value) is int and value > 0


def ids(values, allowed):
    if (not isinstance(values, list) or not values
            or not all(type(k) is str and k in allowed for k in values)
            or len(set(values)) != len(values)):
        raise ValueError("IDs must be unique, approved and nonempty")
    return set(values)


def plan(catalog, budget, proposal=None):
    if type(catalog) is not dict or set(catalog) != {"risks", "tests"} or not positive(budget):
        raise ValueError("provide a risk catalog and positive integer budget")
    weights, tests = catalog["risks"], catalog["tests"]
    if not all(isinstance(m, dict) and m and all(type(k) is str and k.strip() for k in m)
               for m in (weights, tests)):
        raise ValueError("expected nonempty risk and test dictionaries")
    if not all(positive(w) for w in weights.values()) or len(tests) > 18:
        raise ValueError("use positive weights and at most 18 tests")
    coverage = {}
    for name, test in tests.items():
        if type(test) is not dict or set(test) != {"minutes", "covers"} or not positive(test["minutes"]):
            raise ValueError("invalid test definition")
        coverage[name] = ids(test["covers"], weights)

    def evaluate(names):
        cost = sum(tests[n]["minutes"] for n in names)
        hit = set().union(*(coverage[n] for n in names))
        return {"tests": sorted(names), "minutes": cost, "within_budget": cost <= budget,
                "points": sum(weights[k] for k in hit), "uncovered": sorted(set(weights) - hit)}

    winner = evaluate([])
    for size in range(1, len(tests) + 1):
        for names in combinations(sorted(tests), size):
            candidate = evaluate(names)
            if candidate["within_budget"] and (candidate["points"], -candidate["minutes"]) > (
                    winner["points"], -winner["minutes"]):
                winner = candidate
    report = {"budget": budget, "available_points": sum(weights.values()), "optimal": winner}
    if proposal is not None:
        if type(proposal) is not dict or set(proposal) != {"tests"}:
            raise ValueError("suggest only test IDs")
        candidate = evaluate(ids(proposal["tests"], tests))
        report["proposal"] = candidate
        report["gap_points"] = winner["points"] - candidate["points"] if candidate["within_budget"] else None
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--budget", type=int, required=True)
    parser.add_argument("--proposal", type=Path)
    args = parser.parse_args()
    try:
        suggestion = None
        if args.proposal:
            suggestion = json.loads(args.proposal.read_text(encoding="utf-8"))
            if suggestion is None:
                raise ValueError("empty proposal")
        data = json.loads(args.catalog.read_text(encoding="utf-8"))
        print(json.dumps(plan(data, args.budget, suggestion), indent=2))
    except (ValueError, OSError) as exc:
        print(f"prioritize: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
