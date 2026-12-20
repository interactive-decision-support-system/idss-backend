"""Leave-one-scenario-out and per-run carry-over counts for MACS and MACS-NoSession.

Recomputes the KDD draft's sentences "Seven scenarios contributed carry-over checks ...",
"Omitting scenario 1 leaves zero violations in 45 checks for each system" and
"Omitting any other scenario leaves all ten violations in the ablation" from the stored
workshop runs. No model calls. Uses the released analysis code, so the counting rule
(budget tolerance, first-stated vs carry-over) is the one behind the paper's 10/55.

Run from the repository root:
    python3 KDD2027/leave_one_scenario_out.py
Writes KDD2027/leave_one_scenario_out.json.
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "neurips" / "release" / "macs_verifier_audit"
sys.path.insert(0, str(RELEASE))

import analyze_memory_retention as amr  # noqa: E402


def per_scenario_and_run(per_run_results, system_key, scenarios_by_id):
    """Carry-over (applicable, violations) per scenario, and per (run index, scenario)."""
    by_sc = defaultdict(lambda: [0, 0])
    by_run = defaultdict(lambda: [0, 0])
    for run_index, run in enumerate(per_run_results):
        single = amr.analyse([run], system_key, scenarios_by_id)
        for sid, d in single["per_scenario"].items():
            a, v = d["carryover_applicable"], d["carryover_violations"]
            by_sc[int(sid)][0] += a
            by_sc[int(sid)][1] += v
            by_run[run_index][0] += a
            by_run[run_index][1] += v
    return dict(by_sc), dict(by_run)


def main():
    scenarios_by_id = {s["id"]: s for s in amr.load_scenarios()}
    threeway = json.loads(amr.THREEWAY.read_text())
    nosession = json.loads(amr.NOSESSION.read_text())
    systems = {
        "MACS": (threeway["per_run_results"], "idss"),
        "MACS-NoSession": (nosession["per_run_results"], "idss"),
    }
    out = {"source": [amr.THREEWAY.name, amr.NOSESSION.name], "systems": {}}
    for label, (runs, key) in systems.items():
        by_sc, by_run = per_scenario_and_run(runs, key, scenarios_by_id)
        total_a = sum(a for a, _ in by_sc.values())
        total_v = sum(v for _, v in by_sc.values())
        contributing = sorted(s for s, (a, _) in by_sc.items() if a > 0)
        loo = {
            str(s): [total_a - by_sc[s][0], total_v - by_sc[s][1]] for s in contributing
        }
        out["systems"][label] = {
            "carryover_total": [total_a, total_v],
            "scenarios_with_carryover_checks": contributing,
            "per_scenario": {str(s): by_sc[s] for s in sorted(by_sc)},
            "leave_one_out": loo,
            "per_run": {str(r + 1): by_run[r] for r in sorted(by_run)},
            "n_runs": len(runs),
        }
    # Cross-check against the released analysis (paper Table: 0/55 and 10/55).
    released = json.loads((RELEASE / "memory_retention_analysis.json").read_text())
    for label, key in (("MACS", "idss"), ("MACS-NoSession", "idss_nosession")):
        co = released["systems"][key]["carryover"]
        assert out["systems"][label]["carryover_total"] == [co["applicable"], co["violations"]], label
    path = ROOT / "KDD2027" / "leave_one_scenario_out.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    for label, s in out["systems"].items():
        a, v = s["carryover_total"]
        print(f"{label}: carry-over {v}/{a}; scenarios with checks {s['scenarios_with_carryover_checks']}")
        print("  leave one out (applicable, violations):", s["leave_one_out"])
        print("  per run (applicable, violations):", s["per_run"])
    print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
