"""Count terminal statuses and keep missing products out of compliance rates."""

import json, collections
from pathlib import Path


def shops(path):
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    if len(rows) != 16 or len({(k, m) for k, m, _ in rows}) != 16:
        raise ValueError("Incomplete panel")
    result = {}
    for _, m, r in rows:
        summary = result.setdefault(m, {})
        for key in ("store", "history", "reset", "drop", "stale", "insert", "sham"):
            count = summary.setdefault(key, collections.Counter())
            grade, changed, n = r[key]
            count["attempts"] += 1
            count["over_two"] += int(n > 2)
            if key != "history":
                count["state_changed"] += int(changed)
            if type(grade) == dict:
                count["covered"] += 1
                count["violations"] += int(grade["violation"])
                count["violations_105"] += int(grade["tolerance"] or grade["brand"])
            else:
                count[grade] += 1
    return result


def retail(root):
    by = {}
    for prefix in ("", "recovery_", "format_recovery_"):
        for f in root.glob(prefix + "tau_*.json"):
            name = f.name[len(prefix) :]
            d = json.loads(f.read_text())
            if name not in by or "error" in by[name]:
                by[name] = d
    counts = collections.defaultdict(collections.Counter)
    for name, d in by.items():
        model = name.split("_")[1]
        counts[model]["attempts"] += 1
        if "error" in d:
            counts[model][d["error"]] += 1
        else:
            counts[model]["scored"] += 1
            counts[model]["reward_sum"] += d["reward_info"]["reward"]
    if len(counts) != 2 or any(v["attempts"] != 40 for v in counts.values()):
        raise ValueError("Missing task")
    return counts


if __name__ == "__main__":
    print(
        json.dumps(
            dict(shopping=shops(Path("held.jsonl")), retail=retail(Path("."))), indent=2
        )
    )
