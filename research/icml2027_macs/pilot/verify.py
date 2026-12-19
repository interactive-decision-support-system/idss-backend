"""Summarize paired development verdicts offline. No transcript or ID is exported."""
import json
from pathlib import Path
from decimal import Decimal
import sys

HERE = Path(__file__).resolve().parent
MODELS = ("claude-haiku-5-5", "claude-sonnet-5-5")


def require(condition):
    if not condition:
        raise ValueError("Pilot data failed validation")


def aggregate(run):
    cases = json.loads((run / "scenarios_dev.json").read_text())
    ids = {x["scenario_id"] for x in cases if x["split"] == "dev"}
    require(len(ids) == len(cases) == 10)
    result = {"scenarios": len(ids), "judges": {}, "tokens": {}}
    for model in MODELS:
        total = changed = recovered_pairs = 0
        for sid in sorted(ids):
            pair = []
            recovered = False
            for condition in ("raw", "ledger"):
                base = run / "ratings" / f"{sid}_J-{condition}_{model}"
                files = [p for p in (base.with_suffix(".parsed"), base.with_suffix(".recovered")) if p.exists()]
                require(len(files) == 1)
                recovered |= files[0].suffix == ".recovered"
                obj = json.loads(files[0].read_text())
                require(not obj["issues"] and obj["verdicts"])
                pair.append(obj["verdicts"])
            a, b = pair
            require(a.keys() == b.keys())
            total += len(a)
            changed += sum(a[k] != b[k] for k in a)
            if recovered:
                recovered_pairs += len(a)
        result["judges"][model] = dict(pairs=total, changed=changed, recovered_pairs=recovered_pairs)
    # Reservations and settled charges share IDs. Keep the final row per call.
    calls = {x["id"]: x for x in map(json.loads, (run / "usage.jsonl").read_text().splitlines())}
    require({x["model"] for x in calls.values()} == set(MODELS))
    for model in MODELS:
        rows = [x for x in calls.values() if x["model"] == model]
        require(all("tin" in x and "tout" in x and not x["cache_write"] for x in rows))
        result["tokens"][model] = dict(calls=len(rows), inputs=sum(x["tin"] for x in rows),
                                       outputs=sum(x["tout"] for x in rows))
    result["estimated_usd"] = str(sum(Decimal(str(x["usd"])) for x in calls.values()).quantize(Decimal("0.0000001")))
    return result


if __name__ == "__main__":
    saved = json.loads((HERE / "aggregate.json").read_text())
    if len(sys.argv) == 2:
        require(aggregate(Path(sys.argv[1])) == saved)
    else:
        require(len(sys.argv) == 1)
    cost = Decimal(0)
    for model, rates in zip(MODELS, [("0.10", "0.50"), ("2", "10")]):
        row = saved["tokens"][model]
        cost += (row["inputs"] * Decimal(rates[0]) + row["outputs"] * Decimal(rates[1])) / 1000000
        require(saved["judges"][model]["pairs"] == 22)
    require(cost == Decimal(saved["estimated_usd"]))
    print("Private export matched." if len(sys.argv) == 2 else "Aggregate checks only.")
    print("Estimated USD", cost)
