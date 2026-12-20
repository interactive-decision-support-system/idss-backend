"""Pool the held-out laptop study over repeats (rep 0 = original run, reps 1-4 = reruns).

Usage: summarize_reps.py ORIGINAL_held.jsonl RERUN_held.jsonl [...]
Prints, per model and branch, violations among nonempty final lists under the strict
price rule and under the historical 5% tolerance, per repeat and pooled, plus how often
a model returned more than the two requested IDs.
"""
import json, sys, collections

ARMS = ["store", "history", "reset", "drop", "stale", "insert", "sham"]
cells = collections.defaultdict(lambda: collections.Counter())
errors = collections.Counter()
seen = set()
for path in sys.argv[1:]:
    for line in open(path):
        key, model, rec = json.loads(line)
        rep = int(key.rsplit("-", 1)[1])
        if (key, model) in seen:
            raise ValueError(f"duplicate {key} {model}")
        seen.add((key, model))
        if "error" in rec:
            errors[(model, rep, "all", rec["error"])] += 1
            continue
        for arm in ARMS:
            v = rec[arm]
            c = cells[(model, arm, rep)]
            c["attempts"] += 1
            if v[0] == "error":
                errors[(model, rep, arm, v[1])] += 1
                continue
            grade, changed, n = v
            c["over_two"] += int(n > 2)
            if isinstance(grade, dict):
                c["covered"] += 1
                c["strict"] += int(grade["violation"])
                c["tol5"] += int(grade["tolerance"] or grade["brand"])
            else:
                c[grade] += 1
reps = sorted({r for (_, _, r) in cells})
out = {"reps": reps, "cells": {}, "errors": {"|".join(map(str, k)): v for k, v in errors.items()}}
for model in sorted({m for (m, _, _) in cells}):
    for arm in ARMS:
        per = [cells[(model, arm, r)] for r in reps]
        pooled = sum(per, collections.Counter())
        out["cells"][f"{model}|{arm}"] = {
            "per_rep_strict": [f"{c['strict']}/{c['covered']}" for c in per],
            "per_rep_tol5": [f"{c['tol5']}/{c['covered']}" for c in per],
            "pooled_strict": [pooled["strict"], pooled["covered"]],
            "pooled_tol5": [pooled["tol5"], pooled["covered"]],
            "pooled_over_two": [pooled["over_two"], pooled["attempts"]],
            "empty": pooled["empty"], "unknown": pooled["unknown"],
        }
print(json.dumps(out, indent=1))
