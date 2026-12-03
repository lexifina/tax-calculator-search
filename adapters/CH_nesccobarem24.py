"""Switzerland (Neuchâtel / NE): Barèmes d'impôt à la source sur les prestations en capital (Y9/Z9, 2026).
URL: https://www.ne.ch/sites/default/files/2026-01/SCCO_BaremesPrestCapital_IS_2026.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobarem24/source.txt.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarem24'
HEAD = '1100:Impôt à la source sur prestations en capital'
URL = 'https://www.ne.ch/sites/default/files/2026-01/SCCO_BaremesPrestCapital_IS_2026.pdf'
AMOUNTS = [10000, 25000, 50000, 100000, 200000, 300000, 500000, 750000, 1000000, 2000000, 5000000, 6000000]

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Neuchâtel impôt à la source sur prestations en capital (Y9 personnes seules / Z9 personnes mariées, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: 'Neuchâtel impôt à la source sur prestations en capital (2026)'},
    'families': [
        {'name': 'single_capital_benefit', 'income_key': 'wages', 'case': {'age': 65, 'married': False, 'children': [], 'household': {'region': 'NE'}}},
        {'name': 'married_capital_benefit', 'income_key': 'wages', 'case': {'age': 65, 'married': True, 'children': [], 'household': {'region': 'NE'}}},
    ],
    'range': [AMOUNTS[0], AMOUNTS[-1]],
    'step': 1000,
    'edges': [5000000],
}

INPUTS = {
    'prestation en capital brute': 'wages (CHF)',
    'canton': 'household.region (NE)',
    'etat civil': 'married (Y9 single / Z9 married)',
}


def _load_rows():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src, encoding='utf-8') as f:
        lines = f.read().splitlines()
    rows = []
    top = None
    for line in lines:
        m = re.match(r"^\s*(\d[\d']*)\s+(\d[\d']*)\s+(\d+\.\d{2})\s+(\d+\.\d{2})\s*$", line)
        if m:
            lo = int(m.group(1).replace("'", ""))
            hi = int(m.group(2).replace("'", ""))
            rows.append((lo, hi, float(m.group(3)), float(m.group(4))))
            continue
        m2 = re.match(r"^\s*(\d[\d']*)\s+et\s+plus\s+(\d+\.\d{2})\s+(\d+\.\d{2})\s*$", line)
        if m2:
            top = (int(m2.group(1).replace("'", "")), float(m2.group(2)), float(m2.group(3)))
    return rows, top


def _lookup(rows, top, amt):
    if top and amt >= top[0]:
        return top[1], top[2]
    for lo, hi, y9, z9 in rows:
        if lo <= amt <= hi:
            return y9, z9
    raise ValueError(f'amount {amt} out of range for {ID}')


def points():
    rows, top = _load_rows()
    pts = []
    for fam, married, idx, code in [
        ('single_capital_benefit', False, 0, 'Y9'),
        ('married_capital_benefit', True, 1, 'Z9'),
    ]:
        for amt in AMOUNTS:
            rates = _lookup(rows, top, amt)
            rate = rates[idx]
            tax = round(amt * rate / 100.0, 2)
            case = {'age': 65, 'married': married, 'children': [], 'wages': amt, 'household': {'region': 'NE'}}
            pts.append(F.pt(fam, case, amt, {HEAD: tax}, edges=META['edges'], note=f'{code} rate={rate:.2f}%'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
