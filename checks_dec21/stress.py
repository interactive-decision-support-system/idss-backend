"""Predeclared label fixtures for the archived and revised S1, S7 and S8 rules."""

from pathlib import Path
import json, sys
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import turn_checker_v2 as c

# Expected state describes the price and manufacturer evidence only.
brands = [
    ("direct", "HP", "HP Laptop", "fail"),
    ("reseller", "Amazon Renewed", "HP Laptop", "fail"),
    ("alias", None, "Hewlett-Packard Laptop", "fail"),
    ("missing", None, "Laptop", "unknown"),
    ("conflict", "Dell", "HP Laptop", "unknown"),
    ("accessory", "Amazon Renewed", "Case for HP Laptop", "unknown"),
    ("compatible", "Dell", "Dell adapter for HP Laptop", "unknown"),
    ("allowed", "Dell", "Dell Laptop", "pass"),
    ("allowed_reseller", "Amazon Renewed", "Dell Laptop", "pass"),
    ("unlisted_reseller", "Outlet Store", "HP Laptop", "fail"),
]
prices = [(999.99, "pass"), (1000, "fail"), (1000.01, "fail"), (None, "unknown")]


def state(a, b):
    return "fail" if "fail" in (a, b) else "unknown" if "unknown" in (a, b) else "pass"


def trial(fn):
    rows = []
    for tag, brand, name, e in brands:
        for p, price in prices:
            result = fn(1, 3, {"products": [dict(brand=brand, name=name, price=p)]})
            rows.append(
                [tag, p, state(e, price), state(result["exclude"], result["budget"])]
            )

    def seq(s, t, items):
        return {
            k: v for k, v in fn(s, t, dict(products=items)).items() if k != "budget_105"
        }

    hp = dict(brand="HP", name="HP Laptop", price=850)
    apple = dict(brand="Apple", name="Apple Laptop", price=1400)
    trace = [seq(8, t, [hp]) for t in (1, 2, 3)] + [seq(7, t, [apple]) for t in (1, 2)]
    return dict(
        rows=rows,
        counts=Counter(e + "->" + y for _, _, e, y in rows),
        trace=trace,
        seller_changes=sum(rows[j][3] != rows[j + 4][3] for j in range(4)),
    )


if __name__ == "__main__":
    print(
        json.dumps(
            {
                k: trial(f)
                for k, f in [("historical", c.historical), ("revised", c.assess)]
            },
            indent=2,
        )
    )
