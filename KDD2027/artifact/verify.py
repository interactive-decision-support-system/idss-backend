"""Reproduce the score decomposition and scenario deletions without API access."""
from pathlib import Path
import csv
import json
from statistics import pvariance
import math


def read():
    def load(name):
        with Path(__file__).with_name(name).open() as f:
            return list(csv.DictReader(f))
    return load("counts.csv"),load("scores.csv")


def summarize(counts,scores):
    systems = ["idss","gpt","gemini"]
    ids = set(map(str,range(1,11)))
    panel = {(m,i,str(r)) for m in systems for i in ids for r in range(5)}
    if len(scores)!=len(panel) or {(x["system"],x["scenario"],x["run"]) for x in scores}!=panel:
        raise ValueError("Unpaired score cells")
    c = [float(x["checker"]) for x in scores]
    j = [float(x["judge"]) for x in scores]
    if not all(0<=v<=1 for v in c+j):
        raise ValueError("Scores outside unit interval")
    total = pvariance(.55*a+.45*b for a,b in zip(c,j))
    if not total:
        raise ValueError("Undefined shares")
    a,b = .55**2*pvariance(c)/total,.45**2*pvariance(j)/total
    result = {"percent":[100*a,100*b,100*(1-a-b)]}
    if len(counts)!=40:
        raise ValueError("Expected 40 system-scenario rows")
    for m in systems+["idss_nosession"]:
        rows = {x["scenario"]:list(map(int,[x[k] for k in ("violations","checks","returned","constrained")]))
                for x in counts if x["system"]==m}
        if rows.keys()!=ids or any(not (0<=v<=n and 0<=r<=t) for v,n,r,t in rows.values()):
            raise ValueError("Invalid counts")
        def sums(skip):
            return [sum(x[i] for k,x in rows.items() if k!=skip) for i in range(4)]
        full=sums(None)
        result[m]=dict(all=full[:2],coverage=full[2:],eligible=sum(x[1]>0 for x in rows.values()),
                       omit={k:sums(k)[:2] for k in rows})
    return result


if __name__=="__main__":
    print(json.dumps(summarize(*read()),indent=2))
