"""Switzerland (Valais / VS): Valais impôt à la source sur prestations en capital (personnes mariées, 2027).
URL: https://www.vs.ch/documents/d/scc/z_fr_corrige
Fixed-point adapter. Source saved once: raw/CH_vszfrcorri/source.txt.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_vszfrcorri'
HEAD = '1100:Impôt à la source sur prestations en capital'
URL = 'https://www.vs.ch/documents/d/scc/z_fr_corrige'
MARRIED = True
FAM_NAME = 'married_capital_benefit'
AMOUNTS = [10000, 25000, 50000, 100000, 152000, 200000, 300000, 400000, 500000, 600000, 650000]

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Valais impôt à la source sur prestations en capital (personnes mariées, 2027)',
    'tax_year': '2027',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: 'Valais impôt à la source sur prestations en capital (personnes mariées, 2027)'},
    'families': [
        {'name': FAM_NAME, 'income_key': 'wages', 'case': {'age': 65, 'married': MARRIED, 'children': [], 'household': {'region': 'VS'}}},
    ],
    'range': [AMOUNTS[0], AMOUNTS[-1]],
    'step': 5000,
    'edges': [152000],
}

INPUTS = {
    'montant brut de la prestation en capital': 'wages (CHF)',
    'canton': 'household.region (VS)',
    'état civil': 'married',
}


def _load_rows():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src, encoding='utf-8') as f:
        text = f.read()
    rows = []
    pat = re.compile(r'(\d{1,3}(?: \d{3})*|0)\s{2,}(\d{1,3}(?: \d{3})*)\s{2,}(\d+,\d{2})')
    for line in text.splitlines():
        if 'Exemple' in line or 'Fr.' in line:
            continue
        for m in pat.finditer(line):
            lo = int(m.group(1).replace(' ', ''))
            hi = int(m.group(2).replace(' ', ''))
            rate = float(m.group(3).replace(',', '.'))
            if hi > lo and (lo == 0 or hi - lo <= 25000):
                rows.append((lo, hi, rate))
    rows.sort()
    return rows


def _lookup(rows, amt):
    for lo, hi, rate in rows:
        if lo <= amt <= hi:
            return rate
    raise ValueError(f'amount {amt} out of range for {ID}')


def points():
    rows = _load_rows()
    pts = []
    for amt in AMOUNTS:
        rate = _lookup(rows, amt)
        tax = round(amt * rate / 100.0, 2)
        case = {'age': 65, 'married': MARRIED, 'children': [], 'wages': amt, 'household': {'region': 'VS'}}
        pts.append(F.pt(FAM_NAME, case, amt, {HEAD: tax}, note=f'cap={amt} rate={rate:.2f}%'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
