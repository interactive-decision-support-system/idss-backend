"""Separate natural coverage from known faults on edited product lists."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "scripts"))
import turn_checker_v2 as checker

sys.path.insert(0, str(checker.ROOT))
import fault_injection_state_updates as faults


def metrics(tp, fp, fn, tn):
    def ratio(a, b):
        return a / b if b else None

    return dict(
        tp=tp,
        fp=fp,
        fn=fn,
        tn=tn,
        precision=ratio(tp, tp + fp),
        recall=ratio(tp, tp + fn),
        f1=ratio(2 * tp, 2 * tp + fp + fn),
    )


def verdict(s, t, turn):
    a = checker.historical(s, t, turn)
    a.pop("budget_105", None)
    if not a:
        return "inactive"
    if "fail" in a.values():
        return "fail"
    if "no_products" in a.values():
        return "no_products"
    if "unknown" in a.values():
        return "unknown"
    return "pass"


def coverage(rows):
    counts = Counter(rows)
    counts.pop("inactive", None)
    n = sum(counts.values())
    tested = counts["fail"] + counts["pass"]
    return dict(
        counts=counts,
        active=n,
        decided=tested,
        coverage=tested / n if n else None,
        fail_given_decision=counts["fail"] / tested if tested else None,
    )


def run():
    if checker.replay(evaluator=checker.historical) != json.loads((R / "KDD2027/turn_checker_v2.json").read_text()):
        raise ValueError("Archived rule counts changed")
    archived = json.loads(
        (checker.ROOT / "fault_injection_state_updates.json").read_text()
    )["summary"]
    carry = json.loads((checker.ROOT / "fault_injection_carryover.json").read_text())[
        "mutants"
    ]
    originals = {}
    results = {}
    design = defaultdict(Counter)
    paired = {}
    for fname, systems in [
        (
            "geval_multiturn_passatk5_20260421_3way_clean.json",
            ["idss", "gpt", "gemini"],
        ),
        ("geval_multiturn_nosession_ablation.json", ["idss"]),
    ]:
        data = json.loads((checker.ROOT / fname).read_text())["per_run_results"]
        for sysname in systems:
            name = "no_session" if "nosession" in fname else sysname
            rows = {}
            for rep, run in enumerate(data):
                for sc in run:
                    s = sc["id"]
                    turns = sc["systems"][sysname]["turn_results"]
                    for i, turn in enumerate(turns):
                        rows[s, rep, i] = verdict(s, i + 1, turn)
                    if name == "idss":
                        originals[s, rep] = turns
                        for kind, indices in faults.PLAN.get(s, []):
                            for i in indices:
                                changed = faults.mutate(kind, turns, i)
                                design[kind][verdict(s, i + 1, changed[i])] += 1
            results[name] = coverage(rows.values())
            paired[name] = rows
    keys = sorted(k for k, v in paired["idss"].items() if v != "inactive")
    diff = {}
    for name in ("gpt", "gemini", "no_session"):

        def decided(n, k):
            return int(paired[n][k] in ("pass", "fail"))

        cells = np.array(
            [
                [
                    sum(
                        decided("idss", k) - decided(name, k) for k in keys if k[0] == s
                    ),
                    sum(k[0] == s for k in keys),
                ]
                for s in range(1, 11)
            ]
        )
        # Omit a scenario with no active rules from the sampling frame.
        cells = cells[cells[:, 1] > 0]
        ix = np.random.default_rng(20261219).integers(
            len(cells), size=(20000, len(cells))
        )
        x, n = cells[ix].sum(1).T
        diff[name] = dict(
            clusters=len(cells),
            delta_pp=100 * cells[:, 0].sum() / cells[:, 1].sum(),
            interval_pp=np.quantile(100 * x / n, [0.025, 0.975]).tolist(),
        )
    scores = {}
    for signal in ["turn_level_flagged", "s_constraint_flagged", "v2"]:
        c = Counter()
        for kind, r in archived.items():
            if (
                sum(design[kind].values()) != r["n"]
                or r["should_flag"] != faults.SHOULD_FLAG[kind]
            ):
                raise ValueError("Fault design changed")
            flagged = design[kind]["fail"] if signal == "v2" else r[signal]
            c["tp" if r["should_flag"] else "fp"] += flagged
            c["fn" if r["should_flag"] else "tn"] += r["n"] - flagged
        scores[signal] = metrics(*(c[k] for k in ("tp", "fp", "fn", "tn")))
    from copy import deepcopy

    counts = Counter()
    seen = set()
    for m in carry:
        s, t = m["scenario"], m["turn"]
        key = s, m["run"], t, m["constraint"]
        if key in seen:
            raise ValueError("Duplicate carryover mutation")
        seen.add(key)
        turn = deepcopy(originals[s, m["run"]][t - 1])
        rule, val = m["constraint"].split("=")
        target = {"brand": "exclude", "budget": "budget"}[rule]
        if checker.historical(s, t, turn)[target] != "pass":
            raise ValueError("Ineligible baseline")
        if rule == "brand":
            turn["products"][0]["brand"] = val
        else:
            turn["products"][0]["price"] = 1.5 * float(val)
        counts["v2_detected"] += int(checker.historical(s, t, turn)[target] == "fail")
        counts["turn_level_detected"] += int(m["turn_level_detected"])
        counts["s_constraint_detected"] += int(m["s_constraint_detected"])
    counts["n"] = len(seen)
    return dict(
        carryover=counts,
        mutations=scores,
        by_kind=design,
        turns=results,
        coverage_difference=diff,
    )


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
