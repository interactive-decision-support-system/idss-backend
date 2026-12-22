"""Compare frozen and prospective checker policies on the same structured products."""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import turn_checker_v2 as checker


def state(labels):
    labels = {v for k, v in labels.items() if k != "budget_105"}
    if not labels:
        return "inactive"
    return next(v for v in ("fail", "no_products", "unknown", "pass") if v in labels)


def compare():
    out = {}
    for fname, systems in [
        ("geval_multiturn_passatk5_20260421_3way_clean.json", ["idss", "gpt", "gemini"]),
        ("geval_multiturn_nosession_ablation.json", ["idss"]),
    ]:
        runs = json.loads((checker.ROOT / fname).read_text())["per_run_results"]
        if len(runs) != 5:
            raise ValueError("Unexpected repetitions")
        for system in systems:
            cells = {k: Counter() for k in ["original","name","price","both"]}
            transitions = Counter()
            for run in runs:
                if sorted(s["id"] for s in run) != list(range(1, 11)):
                    raise ValueError("Missing scenario")
                for scenario in run:
                    s = scenario["id"]
                    turns = scenario["systems"][system]["turn_results"]
                    if len(turns) != checker.LENGTH[s-1]:
                        raise ValueError("Incomplete turn sequence")
                    for t, turn in enumerate(turns, 1):
                        if not checker.active(s,t):
                            continue
                        current = {}
                        for key, counts in cells.items():
                            scores = checker.assess(s,t,turn,resolve_brand=key in ("name","both"),
                                                    literal_budget=key in ("price","both"))
                            current[key] = state(scores)
                            counts[current[key]] += 1
                        transitions[current["original"] + "->" + current["both"]] += 1
            if sum(transitions.values()) != 115:
                raise ValueError("Active turn count changed")
            out["no_session" if "nosession" in fname else system] = dict(cells, transitions=transitions)
    return out


if __name__ == "__main__":
    print(json.dumps(compare(), sort_keys=True, indent=2))
