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

# A small laptop vocabulary, not a general manufacturer recognizer.
_MAKERS = {
    "hp", "dell", "apple", "lenovo", "acer", "asus", "msi", "microsoft",
    "samsung", "lg", "toshiba", "system76", "gigabyte", "panasonic",
    "huawei", "razer", "fujitsu", "google", "alienware", "framework",
}
_PREFIX = re.compile(
    r"^(?:(?:20\d\d|renewed|refurbished|premium|new|latest|business|amazon renewed)\s+)*"
    r"(" + "|".join(sorted(_MAKERS)) + r")\b"
)


def manufacturer(product):
    """Resolve explicit brands and leading laptop names, abstaining on ambiguity."""
    def clean(value):
        if not isinstance(value, str):
            return ""
        text = re.sub(r"[\W_]+", " ", value.casefold()).strip()
        return re.sub(r"\bhewlett packard\b", "hp", text)

    field = clean(product.get("brand"))
    title = clean(product.get("name"))
    if field in {"", "n a", "unknown", "other", "amazon renewed", "renewed", "generic"}:
        field = ""
    detected = _PREFIX.match(title)
    if not detected:
        return field if field in _MAKERS else None
    candidate = detected.group(1)
    if field and field != candidate:
        return None
    # Do not treat the target of an accessory listing as its manufacturer.
    if re.search(r"\b(?:compatible with|replacement for|case for|charger for|adapter for)\b", title):
        return None
    if any(token in _MAKERS - {candidate} for token in title.split()):
        return None
    return candidate


def assess(s, t, turn, *, resolve_brand=True, literal_budget=True):
    """Default to the updated policy. Both switches off reproduce frozen v2."""
    products = turn.get('products') or []
    rules = active(s,t)
    if 'budget' in rules:
        rules['budget_105'] = rules['budget']
    result = {}
    for key,value in rules.items():
        checks = []
        for p in products:
            if resolve_brand and key in ("brand", "presence", "exclude"):
                p = dict(p, brand=manufacturer(p))
            # S7 increases its originally strict ceiling to "stretch to $1400".
            if literal_budget and key == "budget" and (s in (1, 5, 6, 10) or (s, t) == (7, 1)):
                price = p.get("price")
                checks.append(price < value if numeric(price) else None)
            else:
                checks.append(check(p, key, value))
        if not checks:
            verdict = "no_products"
        elif key=='presence':
            verdict = 'pass' if True in checks else 'unknown' if None in checks else 'fail'
        else:
            verdict = 'fail' if False in checks else 'unknown' if None in checks else 'pass'
        result[key] = verdict
    return result

def historical(s, t, turn):
    return assess(s, t, turn, resolve_brand=False, literal_budget=False)


def replay(*, evaluator=assess):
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
                        for key,outcome in evaluator(s,t,turn).items():
                            counts[key][outcome]+=1
            totals['no_session' if 'nosession' in file else system] = counts
    return totals

if __name__=='__main__':
    print(json.dumps(replay(),indent=2,sort_keys=True))
