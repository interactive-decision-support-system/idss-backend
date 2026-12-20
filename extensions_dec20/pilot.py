import csv, json, re, hashlib, math
from collections import Counter, defaultdict
from pathlib import Path
import os

root = Path(__file__).resolve().parents[1]


def read(f):
    return json.loads(Path(f).read_text())


def rows(f):
    with Path(f).open() as stream:
        return list(csv.DictReader(stream))


def sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()


def review(s, r, limits):
    cap, b = limits[s]
    if not r["price"] or not math.isfinite(float(r["price"])) or float(r["price"]) <= 0:
        raise ValueError
    price = float(r["price"])
    over = bool(cap and (price > cap or s == "H7" and price == cap))

    def named(field):
        return bool(b and re.search(r"\b" + b + r"\b", r[field].casefold()))

    return over or named("brand") or named("name"), over or named("brand")


def macs():
    d = Path(os.environ["REVIEW_FOLDER"])
    limits = read(os.environ["REVIEW_LIMITS"])
    key = rows(d / "key.csv")
    packet = rows(d / "packet.csv")
    ks = {r["item"]: r for r in key}
    assert len(packet) == len(ks) == len(key) == len({r["item"] for r in packet}) == 392
    counts = Counter()
    missed_names = set()
    types = Counter()
    flags = defaultdict(list)
    reduced=defaultdict(list)
    for r in packet:
        k = ks[r["item"]]
        s = k["scenario"]
        flag, brand = review(s, r, limits)
        assert k["checker_strict"] in ("True", "False")
        if flag and not brand:
            missed_names.add(r["name"].strip().casefold())
        counts["flagged"] += flag
        counts["brand_only_miss"] += int(flag and not brand)
        counts["checker_disagreement"] += int(flag != (k["checker_strict"] == "True"))
        counts["reseller_rows"] += r["brand"] == "Amazon Renewed"
        types[r["name"].strip().casefold()] += 1
        cid=k["system"],s,k["run"]
        flags[cid].append(flag)
        reduced[cid].append(brand)
    return dict(
        conversations_missed=sum(any(flags[c]) and not any(reduced[c]) for c in flags),
        distinct_missed_names=len(missed_names),
        counts=counts,
        distinct_names=len(types),
        systems={
            sys: [len(v), sum(v)]
            for sys in sorted({k[0] for k in flags})
            for v in [[any(a) for k, a in flags.items() if k[0] == sys]]
        },
    )


if __name__ == "__main__":
    print(json.dumps(macs(), indent=2, allow_nan=False))
