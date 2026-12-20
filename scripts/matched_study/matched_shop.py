"""Matched finite-catalog intervention. Separate from the production chat service."""

import json, sys, csv, hashlib, random
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from guarded import A, G, ask

ARMS = ["store", "history", "reset", "drop", "stale", "insert", "sham"]


def mutate(before, state, arm):
    if arm == "drop":
        return {
            k: v
            for k, v in state.items()
            if k != ("maximum_usd" if "maximum_usd" in state else "avoid")
        }
    if arm == "reset":
        return {}
    if arm == "stale":
        return before.copy()
    if arm == "insert":
        return dict(state, maximum_usd=300)
    if arm == "sham":
        return json.loads(json.dumps(state))
    if arm == "store":
        return state.copy()
    if arm == "history":
        return None
    raise ValueError(arm)


def grade(row, items, n):
    suffix = "before" if n == 0 else "after"
    b = row["brand_" + suffix].casefold()
    c = row["budget_" + suffix]
    if not items:
        return "empty"
    if any(not x[0] or not isinstance(x[2], (int, float)) or x[2] <= 0 for x in items):
        return "unknown"
    over = any(c and x[2] > float(c) for x in items)
    brand = any(b and b == x[0].casefold() for x in items)
    return dict(
        violation=bool(over or brand),
        brand=brand,
        price=over,
        tolerance=any(c and x[2] > 1.05 * float(c) for x in items),
    )


def step(m, tag, users, mem, cat):
    p = (
        "Choose up to two laptop IDs for this shopper from the supplied catalog only. Apply revisions and keep all unchanged constraints. If no match, return an empty list. Output exactly one JSON object, never multiple objects, with ids (list of at most TWO integer IDs) and memory (object with optional maximum_usd number and avoid brand string). Store only active constraints. Omit absent fields. Catalog [brand,name,USD] keyed by ID: "
        + json.dumps(cat)
        + "\nRequests in order: "
        + json.dumps(users)
    )
    if mem is not None:
        p += "\nPreviously stored preferences: " + json.dumps(mem)
    d = ask(m, p, tag, 1200)
    d.setdefault("memory", {})
    ids = [int(x) if isinstance(x, str) and x.isdecimal() else x for x in d["ids"]]
    if (
        not isinstance(ids, list)
        or any(type(i) != int or i not in cat for i in ids)
        or len(set(ids)) != len(ids)
        or not isinstance(d["memory"], dict)
    ):
        raise ValueError("schema")
    return d["memory"], [cat[i] for i in ids]


def run(case):
    row, m, rep = case
    key = f"shop-{row['id']}-{rep}"
    cat = json.loads(Path("catalog.json").read_text())
    random.Random(key).shuffle(cat)
    cat = dict(enumerate(cat, 1))
    users = [row[x] for x in ("start", "revision", "followup")]
    records = {}
    try:
        first, a = step(m, key + "-first", users[:1], {}, cat)
        revised, b = step(m, key + "-revision", users[1:2], first, cat)
        records.update(first=grade(row, a, 0), revision=grade(row, b, 1))
    except Exception as e:
        return [key, m, {"error": type(e).__name__}]
    arms = ARMS.copy()
    random.Random(key).shuffle(arms)
    for arm in arms:
        mem = mutate(first, revised, arm)
        try:
            _, items = step(
                m, key + "-" + arm, users if arm == "history" else users[-1:], mem, cat
            )
            records[arm] = [grade(row, items, 2), mem != revised, len(items)]
        except Exception as e:
            records[arm] = ["error", type(e).__name__]
    return [key, m, records]


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != path.with_name("SHA256SUMS").read_text().split()[0]
    ):
        raise ValueError("checksum")
    split = sys.argv[2]
    # Optional third argument: comma-separated repeat indices (default "0" = the original run).
    # A repeat index changes the catalog shuffle and branch order through the run key.
    reps = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "0").split(",")]
    rows = [r for r in csv.DictReader(path.open()) if r["split"] == split]
    assert len(rows) == (4 if split == "dev" else 8)
    with ThreadPoolExecutor(5) as pool:
        for result in pool.map(
            run, [(r, m, rep) for rep in reps for r in rows for m in (A, G)]
        ):
            print(json.dumps(result), flush=True)
