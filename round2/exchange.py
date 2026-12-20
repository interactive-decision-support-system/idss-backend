"""Check omissions using independent, static retail reference actions."""

import ast, sys, json, hashlib
from pathlib import Path
from collections import Counter


def state(items, pairs):
    s = Counter(list(items))
    for old, new in pairs:
        if s[old] <= 0:
            raise ValueError("absent item")
        s[old] -= 1
        s[new] += 1
    return +s


def run(folder):
    src, prod, orders = [
        (folder / n).read_bytes()
        for n in ["tasks_test.py", "products.json", "orders.json"]
    ]
    assert [hashlib.sha256(b).hexdigest() for b in [src, prod, orders]] == [
        "6f09468923c6cfb6162e94fe659264d6aee70816c18d51278fb4a581db7765a4",
        "a9eabcc1a9742c5f5288c2779acce52b9308423383ed24706bbaf0889f762a0f",
        "2598a12586d28f2d6bd16bc86f4c800029b6af18e0abb5c475ef5c869c11ced1",
    ]
    catalog = json.loads(prod)
    db = json.loads(orders)
    count = Counter()
    for task in ast.walk(ast.parse(src)):
        if not isinstance(task, ast.Call) or getattr(task.func, "id", None) != "Task":
            continue
        count["tasks"] += 1
        hit = False
        for a in next(k.value for k in task.keywords if k.arg == "actions").elts:
            kw = {k.arg: k.value for k in a.keywords}
            if ast.literal_eval(kw["name"]) != "exchange_delivered_order_items":
                continue
            count["actions"] += 1
            d = ast.literal_eval(kw["kwargs"])
            order = db[d["order_id"]]
            items = {x["item_id"]: x["product_id"] for x in order["items"]}
            pairs = list(zip(d["item_ids"], d["new_item_ids"], strict=True))
            if (
                order["status"] != "delivered"
                or len(items) != len(order["items"])
                or len(set(d["item_ids"])) != len(pairs)
                or not pairs
                or not all(
                    o in items
                    and o != n
                    and catalog[items[o]]["variants"].get(n, {}).get("available")
                    for o, n in pairs
                )
            ):
                count["excluded"] += 1
                continue
            expected = state(items, pairs)
            if expected == Counter(list(items)):
                count["no_change"] += 1
                continue
            hit = True
            count["clean"] += 1
            for i in range(len(pairs)):
                got = state(items, pairs[:i] + pairs[i + 1 :])
                count["omissions"] += 1
                count["exact_flags"] += got != expected
                count["any_change_flags"] += got == Counter(list(items))
        count["eligible_tasks"] += hit
    return dict(count)


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=2))
