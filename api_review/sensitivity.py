"""Symmetric class agreement among decided rows, and bounds over abstentions."""


def summarize(cells):
    if not cells or any(
        len(r) != 6 or any(type(x) != int or x < 0 for x in r) for r in cells.values()
    ):
        raise ValueError("bad counts")
    a, b, u, c, d, v = map(sum, zip(*cells.values()))

    def pct(x, n):
        return round(100 * x / n, 3) if n else None

    n = a + b + c + d
    return dict(
        positive=pct(2 * d, 2 * d + b + c),
        negative=pct(2 * a, 2 * a + b + c),
        agreement=pct(a + d, n),
        bounds=[pct(a + d, n + u + v), pct(a + d + u + v, n + u + v)],
    )


if __name__ == "__main__":
    from pathlib import Path
    import json

    x = json.loads(Path(__file__).with_name("outcomes.json").read_text())
    for k in [None] + sorted(x):
        print(k, summarize({i: v for i, v in x.items() if i != k}))
