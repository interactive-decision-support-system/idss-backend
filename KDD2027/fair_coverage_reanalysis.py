"""Coverage-controlled re-analysis of the stored three-way workshop runs. No model calls.

Two views that do not let a system lower its violation rate by returning fewer products:

1. Common turns: keep only (run, scenario, turn) cells with an active constraint where
   MACS, GPT+Catalog and Gemini+Catalog all returned structured products, and count
   first-stated and carry-over violations on that shared set. Runs are paired by index
   in the three-way file, so each system faces the same scripted turn.
2. Full denominator: classify every constrained turn per system as violation, compliant,
   or one of the labelled non-product behaviours (clarify, no match, info, prose
   recommendations, provider error), so no turn drops out of the table.

Counting rule (budget tolerance, first-stated vs carry-over) comes from the released
analyze_memory_retention.py, so totals reproduce the paper's Table 3.

Run from the repository root:  python3 KDD2027/fair_coverage_reanalysis.py
Writes KDD2027/fair_coverage_reanalysis.json.
"""

import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "neurips" / "release" / "macs_verifier_audit"
sys.path.insert(0, str(RELEASE))
import analyze_memory_retention as amr  # noqa: E402

SYSTEMS = {"idss": "MACS", "gpt": "GPT+Catalog", "gemini": "Gemini+Catalog"}


def cells(per_run_results, scenarios_by_id):
    """Yield (run, scenario, turn, system, products, instances, first) for constrained turns."""
    for r, run in enumerate(per_run_results):
        for sc in run:
            ptc = scenarios_by_id[sc["id"]].get("per_turn_constraints") or []
            if not ptc:
                continue
            first = amr.first_stated(ptc)
            for key in SYSTEMS:
                res = sc["systems"].get(key)
                if res is None:
                    continue
                turns = res.get("turn_results") or []
                for ti, cons in enumerate(ptc):
                    if ti >= len(turns):
                        break
                    insts = amr.turn_instances(cons or {})
                    if insts:
                        yield r, sc["id"], ti, key, turns[ti].get("products") or [], insts, first


def count(rows):
    c = Counter()
    for _, _, ti, _, products, insts, first in rows:
        for inst in insts:
            bucket = "carryover" if first[inst] < ti else "first_stated"
            c[bucket + "_applicable"] += 1
            c[bucket + "_violations"] += int(amr.instance_violated(inst, products))
        c["turns"] += 1
        c["turns_with_violation"] += int(any(amr.instance_violated(i, products) for i in insts))
    return c


def scenario_bootstrap(rows_by_scenario, stat, n=10000, seed=20261219):
    """95% percentile interval, resampling scenarios with replacement."""
    rng = random.Random(seed)
    ids = sorted(rows_by_scenario)
    vals = []
    for _ in range(n):
        sample = [rows_by_scenario[rng.choice(ids)] for _ in ids]
        vals.append(stat([x for s in sample for x in s]))
    vals.sort()
    return [round(vals[int(0.025 * n)], 3), round(vals[int(0.975 * n) - 1], 3)]


def main():
    scen = {s["id"]: s for s in amr.load_scenarios()}
    threeway = json.loads(amr.THREEWAY.read_text())
    rows = list(cells(threeway["per_run_results"], scen))

    has_products = defaultdict(set)
    for r, sid, ti, key, products, *_ in rows:
        if products:
            has_products[(r, sid, ti)].add(key)
    common = {k for k, v in has_products.items() if v == set(SYSTEMS)}
    all_turns = {(r, sid, ti) for r, sid, ti, *_ in rows}

    labels = json.loads((RELEASE / "nonproduct_turn_labels.json").read_text())["turns"]
    label_of = {(t["system"], t["run"], t["scenario"], t["turn"] - 1): t["label"] for t in labels}

    out = {"source": amr.THREEWAY.name, "constrained_turns_per_system": len(all_turns),
           "common_turns": len(common), "systems": {}}
    for key, name in SYSTEMS.items():
        mine = [x for x in rows if x[3] == key]
        with_p = [x for x in mine if x[4]]
        com = [x for x in mine if (x[0], x[1], x[2]) in common]
        by_sc = defaultdict(list)
        for x in com:
            by_sc[x[1]].append(x)
        full = Counter()
        for x in mine:
            if x[4]:
                full["violation" if any(amr.instance_violated(i, x[4]) for i in x[5]) else "compliant"] += 1
            else:
                full[label_of.get((key, x[0], x[1], x[2]), "UNLABELLED")] += 1
        c_all, c_com = count(with_p), count(com)
        out["systems"][name] = {
            "turns_with_products": len(with_p),
            "all_product_turns": dict(c_all),
            "common_turns": dict(c_com),
            "common_turn_violation_rate_ci95": scenario_bootstrap(
                by_sc, lambda xs: (sum(any(amr.instance_violated(i, x[4]) for i in x[5]) for x in xs) / len(xs)) if xs else 0.0),
            "full_denominator": dict(full),
        }
    # Reproduce the paper's coverage counts.
    released = json.loads((RELEASE / "memory_retention_analysis.json").read_text())["systems"]
    for key, name in SYSTEMS.items():
        assert out["systems"][name]["turns_with_products"] == released[key]["coverage"]["turns_with_products"], name
        assert out["systems"][name]["all_product_turns"].get("carryover_violations", 0) == released[key]["carryover"]["violations"], name
    path = ROOT / "KDD2027" / "fair_coverage_reanalysis.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(f"constrained turns per system: {len(all_turns)}; turns where all three returned products: {len(common)}")
    for name, s in out["systems"].items():
        c = s["common_turns"]
        print(f"{name:15s} products {s['turns_with_products']:3d}/105 | common turns: violating turns "
              f"{c.get('turns_with_violation',0)}/{c.get('turns',0)} CI {s['common_turn_violation_rate_ci95']}, "
              f"carry-over {c.get('carryover_violations',0)}/{c.get('carryover_applicable',0)}, "
              f"first-stated {c.get('first_stated_violations',0)}/{c.get('first_stated_applicable',0)}")
        print(f"{'':15s} full 105: {s['full_denominator']}")
    print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
