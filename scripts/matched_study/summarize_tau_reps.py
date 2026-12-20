"""Pool official tau^2-bench retail results over seeds.

Usage: summarize_tau_reps.py ORIGINAL_DIR RERUN_DIR
Seed 0 is read from ORIGINAL_DIR with totals.retail (first launch plus recovery files);
seeds >= 1 are read from RERUN_DIR/rep<k>/ as written by tau_repeat.py.
A task counts as scored when the harness returned a reward; otherwise it is unscored.
"""
import json, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import totals

orig, rerun = Path(sys.argv[1]), Path(sys.argv[2])
out = {}
r0 = totals.retail(orig)
for m, c in r0.items():
    out.setdefault(m, {})["0"] = dict(attempts=c["attempts"], scored=c["scored"],
                                      successes=c["reward_sum"], unscored=c["attempts"] - c["scored"])
for d in sorted(rerun.glob("rep*")):
    k = d.name[3:]
    c = collections.defaultdict(collections.Counter)
    for f in d.glob("tau_*.json"):
        m = f.stem[len("tau_"):].rsplit("_", 1)[0]
        r = json.loads(f.read_text())
        c[m]["attempts"] += 1
        if "error" in r:
            c[m]["unscored"] += 1
        else:
            c[m]["scored"] += 1
            c[m]["successes"] += r["reward_info"]["reward"] if r.get("reward_info") else 0
    for m, v in c.items():
        out.setdefault(m, {})[k] = dict(attempts=v["attempts"], scored=v["scored"],
                                        successes=v["successes"], unscored=v["unscored"])
for m, seeds in out.items():
    if any(s["attempts"] != 40 for s in seeds.values()):
        raise ValueError(f"missing task for {m}")
    pooled = collections.Counter()
    for s in seeds.values():
        pooled.update(s)
    seeds["pooled"] = dict(pooled)
print(json.dumps(out, indent=1))
