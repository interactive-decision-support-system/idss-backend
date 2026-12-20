"""Score a live revision run (D1-D4 or H1-H8). No model calls.

Usage: python3 analyze_live.py SPLIT MAIN.json NOSESSION.json OUT.json
SPLIT is dev or heldout; scenarios come from the locked scenarios.csv.

For every (system, scenario, run, turn) the cell is one of:
  violation / compliant (structured products returned), or no_products with the harness's
  recorded response type. Missing prices are counted separately and never as compliant.
Violations are scored two ways: strict (price > limit) and the historical 5% rule.
Brand: any returned product whose brand or name contains the excluded brand.
Primary outcome: final turn. Also reported: all constrained turns, carry-over turns,
and the coverage-controlled set where every system returned products.
"""
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from revision_dev import price_flags  # noqa: E402

CSV = Path.home() / "Documents/idss-backend/KDD2027/revision_check/scenarios.csv"


def constraints(row, suffix):
    out = {}
    if row["budget_" + suffix]:
        out["budget"] = int(row["budget_" + suffix])
    if row["brand_" + suffix]:
        out["brand"] = row["brand_" + suffix]
    return out


def score(products, cons):
    """Return (strict_violation, tol_violation, missing_price) for one turn's products."""
    strict = tol = missing = False
    for p in products:
        name = ((p.get("brand") or "") + " " + (p.get("name") or "")).lower()
        if cons.get("brand") and cons["brand"].lower() in name:
            strict = tol = True
        if cons.get("budget"):
            f = price_flags(p.get("price"), cons["budget"])
            if f is None:
                missing = True
            else:
                strict |= f[0]
                tol |= f[1]
    return strict, tol, missing


def response_kind(turn):
    for k in ("response_type", "type", "error"):
        if turn.get(k):
            return str(turn[k])[:40]
    return "no_products"


def collect(path, label_map):
    data = json.loads(Path(path).read_text())
    for r, run in enumerate(data["per_run_results"]):
        for sc in run:
            for key, res in sc["systems"].items():
                name = label_map.get(key, key)
                for ti, t in enumerate(res.get("turn_results") or []):
                    yield name, sc["id"], r, ti, t


def main(split, main_json, nosession_json, out_json):
    rows = {r["id"]: r for r in csv.DictReader(CSV.open()) if r["split"] == split}
    cells = []
    sources = [(main_json, {"idss": "MACS", "gpt": "GPT+Catalog", "gemini": "Gemini+Catalog"}),
               (nosession_json, {"idss": "MACS-NoSession"})]
    for path, lm in sources:
        for name, sid, r, ti, t in collect(path, lm):
            row = rows[sid]
            cons = constraints(row, "before" if ti == 0 else "after")
            prods = t.get("products") or []
            s, tol, miss = score(prods, cons) if prods else (None, None, None)
            carry = ti == 2 or (ti == 1 and any(
                constraints(row, "before").get(k) == v for k, v in constraints(row, "after").items()))
            cells.append(dict(system=name, scenario=sid, run=r, turn=ti, n_products=len(prods),
                              strict=s, tol=tol, missing_price=miss, carryover_turn=carry,
                              kind=None if prods else response_kind(t)))
    systems = sorted({c["system"] for c in cells})
    has = defaultdict(set)
    for c in cells:
        if c["n_products"]:
            has[(c["scenario"], c["run"], c["turn"])].add(c["system"])
    common = {k for k, v in has.items() if v == set(systems)}

    def summarize(sel):
        prod = [c for c in sel if c["n_products"]]
        return dict(cells=len(sel), with_products=len(prod),
                    strict=sum(c["strict"] for c in prod), five_pct=sum(c["tol"] for c in prod),
                    missing_price=sum(bool(c["missing_price"]) for c in prod),
                    no_product_kinds=dict(Counter(c["kind"] for c in sel if not c["n_products"])))

    def boot(sel, field, n=10000, seed=20261219):
        by = defaultdict(list)
        for c in sel:
            if c["n_products"]:
                by[c["scenario"]].append(c[field])
        ids = sorted(by)
        if not ids:
            return None
        rng, vals = random.Random(seed), []
        for _ in range(n):
            xs = [x for _ in ids for x in by[rng.choice(ids)]]
            vals.append(sum(xs) / len(xs))
        vals.sort()
        return [round(vals[int(.025 * n)], 3), round(vals[int(.975 * n) - 1], 3)]

    out = {"split": split, "sources": [str(main_json), str(nosession_json)],
           "common_cells": len(common), "systems": {}}
    for s in systems:
        mine = [c for c in cells if c["system"] == s]
        final = [c for c in mine if c["turn"] == 2]
        carry = [c for c in mine if c["carryover_turn"]]
        com = [c for c in mine if (c["scenario"], c["run"], c["turn"]) in common]
        loo = {}
        for sid in sorted(rows):
            rest = [c for c in final if c["scenario"] != sid and c["n_products"]]
            loo[sid] = sum(c["strict"] for c in rest) / len(rest) if rest else None
        out["systems"][s] = dict(
            final_turn=summarize(final), final_turn_strict_ci95=boot(final, "strict"),
            final_turn_5pct_ci95=boot(final, "tol"), all_turns=summarize(mine),
            carryover_turns=summarize(carry), common_cells=summarize(com),
            final_turn_strict_rate_leave_one_scenario_out=loo)
    Path(out_json).write_text(json.dumps(out, indent=2) + "\n")
    print(f"common cells (all systems returned products): {len(common)}")
    for s, v in out["systems"].items():
        f, c = v["final_turn"], v["common_cells"]
        print(f"{s:16s} final: products {f['with_products']}/{f['cells']}, strict {f['strict']} "
              f"{v['final_turn_strict_ci95']}, 5% {f['five_pct']}, missing price {f['missing_price']}, "
              f"no-product {f['no_product_kinds']} | common: strict {c['strict']}/{c['with_products']}, 5% {c['five_pct']}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
