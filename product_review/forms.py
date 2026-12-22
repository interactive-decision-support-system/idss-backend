"""Local product review. Keep packets, crosswalk and ratings private."""

import csv, json, secrets, sys
from pathlib import Path
from collections import Counter, defaultdict

FIELDS = ["turn1", "turn2", "turn3", "name", "brand", "price"]
HEADER = ["alias", *FIELDS, "verdict", "reason"]


def load(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def prepare(src, out):
    groups = defaultdict(list)
    for x in load(src):
        groups[tuple(x[k] for k in FIELDS)].append(x["item"])
    orig = [i for v in groups.values() for i in v]
    if len(groups) != 264 or len(orig) != 392 or len(set(orig)) != 392:
        raise ValueError("source mismatch")
    if out.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Use private storage")
    out.mkdir(mode=0o700)
    keys = {}
    for n in ["first", "second"]:
        cases = list(groups)
        secrets.SystemRandom().shuffle(cases)
        with (out / f"{n}.csv").open("x", newline="") as f:
            w = csv.writer(f)
            w.writerow(HEADER)
            for t in cases:
                uid = secrets.token_hex(16)
                keys[uid] = groups[t]
                w.writerow([uid, *t, "", ""])
    (out / "PRIVATE.json").write_text(json.dumps(keys))


def check(original, completed):
    expected = {r["alias"]: r for r in original}
    if (
        not expected
        or len(expected) != len(original)
        or len(completed) != len(original)
        or {r["alias"] for r in completed} != set(expected)
    ):
        raise ValueError("missing or duplicate")
    for r in completed:
        if set(r) != set(HEADER) or any(
            r[k] != expected[r["alias"]][k] for k in FIELDS
        ):
            raise ValueError("changed input")
        if r["verdict"] not in ("pass", "violation", "unclear", "skip") or (
            r["verdict"] != "skip" and not (r["reason"] or "").strip()
        ):
            raise ValueError("incomplete rating")
    return {r["alias"]: r["verdict"] for r in completed}


def compare(root, a, b):
    keys = json.loads((root / "PRIVATE.json").read_text())

    def mapped(name, path):
        vals = check(load(root / (name + ".csv")), load(path))
        return {tuple(keys[k]): v for k, v in vals.items()}

    x, y = mapped("first", a), mapped("second", b)
    if (
        len(x) != 264
        or x.keys() != y.keys()
        or len({i for ids in x for i in ids}) != 392
    ):
        raise ValueError("invalid pairing")
    return dict(Counter(x[k] + " / " + y[k] for k in x))


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare(*map(Path, sys.argv[2:]))
    elif sys.argv[1] == "compare":
        print(compare(*map(Path, sys.argv[2:])))
    else:
        raise ValueError("choose prepare or compare")
