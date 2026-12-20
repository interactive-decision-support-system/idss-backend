"""Translate the private D1-D4 development CSV for run_multiturn_geval."""
import csv
import hashlib
from decimal import Decimal
from pathlib import Path


def load_dev(path):
    path = Path(path)
    expected = path.with_name('SHA256SUMS').read_text().split()[0]
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Scenario checksum mismatch')
    with path.open(newline='') as stream:
        rows = [r for r in csv.DictReader(stream) if r['split']=='dev']
    if sorted(r['id'] for r in rows)!=['D1','D2','D3','D4']:
        raise ValueError('Expected exactly the four development cases')
    return [adapt(r) for r in rows]


def adapt(row):
    if row['split']!='dev' or row['id'] not in ('D1','D2','D3','D4'):
        raise ValueError('Development only')
    def state(suffix):
        result = {}
        if row['budget_'+suffix]:
            result['budget_max_usd'] = int(row['budget_'+suffix])
        if row['brand_'+suffix]:
            result['excluded_brands'] = [row['brand_'+suffix]]
        return result
    before,after=state('before'),state('after')
    return dict(id=row['id'], name='Development '+row['id'], category='mind_change',
                description='Revised laptop request', quality_note='Follow the latest request.',
                turns=[row[k] for k in ('start','revision','followup')],
                per_turn_constraints=[before,after,after.copy()], final_constraints=after.copy(),
                check_final_brand_exclusion=after.get('excluded_brands',[]))


def price_flags(price, limit):
    """Return exact and legacy over-budget flags. Missing prices cannot pass."""
    if limit is None or price is None:
        return None
    p,b=Decimal(str(price)),Decimal(str(limit))
    if not p.is_finite() or not b.is_finite() or min(p,b)<=0:
        return None
    return p>b, p>b*Decimal('1.05')


def load_heldout(path, freeze_file):
    """Load H1-H8 only after the settings are frozen.

    freeze_file is the pre-specification; it must exist and list this CSV's checksum,
    so the held-out cases cannot be opened before the run settings are written down.
    """
    path, freeze_file = Path(path), Path(freeze_file)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != path.with_name('SHA256SUMS').read_text().split()[0]:
        raise ValueError('Scenario checksum mismatch')
    if digest not in freeze_file.read_text():
        raise ValueError('Freeze file does not record this scenario checksum')
    with path.open(newline='') as stream:
        rows = [r for r in csv.DictReader(stream) if r['split'] == 'heldout']
    if sorted(r['id'] for r in rows) != ['H%d' % i for i in range(1, 9)]:
        raise ValueError('Expected exactly the eight held-out cases')
    out = []
    for r in rows:
        tmp = dict(r, split='dev', id='D1')   # reuse the dev translation unchanged
        sc = adapt(tmp)
        sc.update(id=r['id'], name='Held-out ' + r['id'])
        out.append(sc)
    return out
