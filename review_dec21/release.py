"""Make a fixed anonymous archive from a positive list, excluding transcripts."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
out = root / "KDD2027"
sources = {n: out/"artifact"/n for n in
           ("README.md","counts.csv","scores.csv","results.json","verify.py","test_verify.py")}
for rel in ("api_review/sensitivity.py", "api_review/test_sensitivity.py", "checks_dec21/stress.py", "checks_dec21/results.json", "checks_dec21/test_stress.py", "api_review/README.md", "api_review/verify.py", "api_review/outcomes.json", "scripts/turn_checker_v2.py", "scripts/test_reseller.py", "review_dec21/replay.py",
            "review_dec21/results.json", "robustness_dec19/results.json",
            "round2/result.json", "round2/exchange.py", "round2/README.md",
            "extensions_dec20/results.json", "extensions_dec20/pilot.py"):
    sources[rel] = root / rel
data = {k: v.read_bytes() for k,v in sources.items()}
data["SHA256SUMS"] = "".join(f"{sha256(data[k]).hexdigest()}  {k}\n" for k in sorted(data)).encode()
with ZipFile(out/"anonymous-audit.zip","w") as z:
    for name in sorted(data):
        z.writestr(ZipInfo(name),data[name],compress_type=ZIP_DEFLATED)
