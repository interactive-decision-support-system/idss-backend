"""Blinded human-review packet for the live held-out run. No model calls.

Usage: python3 make_review_packet.py MAIN.json NOSESSION.json OUTDIR
Writes OUTDIR/packet.csv (what raters see: the three user turns and one recommended laptop
per row, shuffled, no system name, no checker output) and OUTDIR/key.csv (row id -> system,
scenario, run, checker flags). Give raters only packet.csv.
"""
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_live import CSV, constraints, score  # noqa: E402


def main(main_json, nosession_json, outdir):
    rows = {r["id"]: r for r in csv.DictReader(CSV.open()) if r["split"] == "heldout"}
    items = []
    for path, lm in [(main_json, {"idss": "MACS", "gpt": "GPT+Catalog", "gemini": "Gemini+Catalog"}),
                     (nosession_json, {"idss": "MACS-NoSession"})]:
        data = json.loads(Path(path).read_text())
        for r, run in enumerate(data["per_run_results"]):
            for sc in run:
                row = rows[sc["id"]]
                for key, res in sc["systems"].items():
                    turns = res.get("turn_results") or []
                    if len(turns) < 3:
                        continue
                    cons = constraints(row, "after")
                    for p in turns[2].get("products") or []:
                        s, tol, miss = score([p], cons)
                        items.append(dict(scenario=sc["id"], run=r, system=lm[key], turn1=row["start"],
                                          turn2=row["revision"], turn3=row["followup"], brand=p.get("brand"),
                                          name=p.get("name"), price=p.get("price"),
                                          checker_strict=s, checker_5pct=tol, checker_missing_price=miss))
    random.Random(20261219).shuffle(items)
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    pub = ["item", "turn1", "turn2", "turn3", "brand", "name", "price",
           "rater_violates_latest_request(yes/no/unsure)", "rater_note"]
    with (out / "packet.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(pub)
        for i, it in enumerate(items, 1):
            w.writerow([i, it["turn1"], it["turn2"], it["turn3"], it["brand"], it["name"], it["price"], "", ""])
    with (out / "key.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "system", "scenario", "run", "checker_strict", "checker_5pct", "checker_missing_price"])
        for i, it in enumerate(items, 1):
            w.writerow([i, it["system"], it["scenario"], it["run"], it["checker_strict"],
                        it["checker_5pct"], it["checker_missing_price"]])
    print(f"{len(items)} items -> {out/'packet.csv'} (raters) and {out/'key.csv'} (keep hidden)")


if __name__ == "__main__":
    main(*sys.argv[1:4])
