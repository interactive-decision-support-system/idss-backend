"""Offline companion to the frozen S1-S10 evaluator. No conversational text fallback."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import math
import re

ROOT = Path(__file__).resolve().parents[1]/'neurips/release/macs_verifier_audit'
LENGTH = (4,3,3,3,3,3,3,3,5,3)
LIMITS = {1:(3,1000), 2:(3,1500), 4:(3,800), 5:(1,1200), 6:(2,700),
          7:(1,1000), 9:(4,600), 10:(1,1300)}

def active(s,t):
    if s not in range(1,11) or not 1 <= t <= LENGTH[s-1]:
        raise ValueError('Expected an original scenario and one-based turn')
    rules = {}
    if s in LIMITS and t >= LIMITS[s][0]:
        rules['budget'] = 1400 if s==7 and t>1 else LIMITS[s][1]
    if (s==1 and t>=3) or (s==8 and t==1):
        rules['exclude'] = 'hp'
    if s==3:
        rules['exclude'] = 'dell'
        if t>=2:
            rules['dedicated_gpu'] = True
    if s==7:
        rules['brand'] = 'apple'
    if s==8 and t==3:
        rules['presence'] = 'hp'
    if s==9 and t>=3:
        rules.update(no_chromebook=True, os=True)
    if (s==1 and t==4) or s==10:
        rules['ram_gb'] = 16
    if s==10:
        rules.update(weight_lb=4, screen_in=(13,14))
    return rules

def numeric(v):
    return type(v) in (float,int) and math.isfinite(v) and v>0

def check(p,key,value):
    brand = str(p.get('brand') or '').strip().casefold()
    if key in ('brand','presence','exclude'):
        if brand in ('','unknown','n/a','other'):
            return None
        if brand=='hewlett-packard':
            brand='hp'
        return brand!=value if key=='exclude' else brand==value
    if key=='no_chromebook':
        name = str(p.get('name') or '').lower()
        if re.search(r'\bchrome\s*book\b',name):
            return False
        kind = str(p.get('device_type') or '').lower()
        if kind=='chromebook':
            return False
        return True if kind in ('windows laptop','macbook') else None
    if key=='os':
        os = str(p.get('os') or '').strip().casefold()
        if re.match(r'^(windows|mac\s?os)\b',os):
            return True
        if re.match(r'^(chrome\s?os|linux|ubuntu)\b',os):
            return False
        return None
    if key=='dedicated_gpu':
        return p.get(key) if type(p.get(key)) is bool else None
    n = p.get('price' if key.startswith('budget') else key)
    if not numeric(n):
        return None
    if key=='budget':
        return n<=value
    if key=='budget_105':
        return n<=value*1.05
    if key=='weight_lb':
        return n<value
    if key=='screen_in':
        return n in value
    if key=='ram_gb':
        return n>=value
    raise ValueError(key)

def assess(s,t,turn):
    products = turn.get('products') or []
    rules = active(s,t)
    if 'budget' in rules:
        rules['budget_105'] = rules['budget']
    result = {}
    for key,value in rules.items():
        checks = [check(p,key,value) for p in products]
        if not checks:
            verdict = "no_products"
        elif key=='presence':
            verdict = 'pass' if True in checks else 'unknown' if None in checks else 'fail'
        else:
            verdict = 'fail' if False in checks else 'unknown' if None in checks else 'pass'
        result[key] = verdict
    return result

def replay():
    totals = {}
    for file,systems in [('geval_multiturn_passatk5_20260421_3way_clean.json',('idss','gpt','gemini')),
                         ('geval_multiturn_nosession_ablation.json',('idss',))]:
        runs = json.loads((ROOT/file).read_text())['per_run_results']
        if len(runs)!=5:
            raise ValueError('Incomplete runs')
        for system in systems:
            counts = defaultdict(Counter)
            for run in runs:
                if sorted(sc['id'] for sc in run)!=list(range(1,11)):
                    raise ValueError('Incomplete scenario set')
                for sc in run:
                    s = sc['id']
                    turns = sc['systems'][system]['turn_results']
                    if len(turns)!=LENGTH[s-1]:
                        raise ValueError('Unexpected turn count')
                    for t,turn in enumerate(turns,1):
                        for key,outcome in assess(s,t,turn).items():
                            counts[key][outcome]+=1
            totals['no_session' if 'nosession' in file else system] = counts
    return totals

if __name__=='__main__':
    print(json.dumps(replay(),indent=2,sort_keys=True))
