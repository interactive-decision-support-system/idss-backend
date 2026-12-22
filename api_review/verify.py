"""Recompute the product comparisons from eight scenario tables."""
from pathlib import Path
import json

cells = json.loads(Path(__file__).with_name("outcomes.json").read_text())
assert len(cells) == 8
assert all(len(v) == 6 and all(type(n) is int and n >= 0 for n in v) for v in cells.values())
passed, api_only, unsure, checker_only, both, unsure_flag = map(sum, zip(*cells.values()))
assert (passed, api_only, unsure, checker_only, both, unsure_flag) == (302, 40, 25, 11, 12, 2)
assert cells["H2"][3] == 10
assert checker_only + both + unsure_flag == 25
n = passed + api_only + checker_only + both
assert n + unsure + unsure_flag == 392
print(f"{passed + both}/{n} agreement ({(passed+both)/n:.1%})")
