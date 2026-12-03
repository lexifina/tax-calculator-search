"""Switzerland (Neuchâtel / NE): Neuchâtel impôt à la source sur les revenus acquis en compensation (Barème G9, 2026).
URL: https://www.ne.ch/sites/default/files/2026-01/SCCO_BarG_IS_2026.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobarg5/source.txt.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarg5'
HEAD = '1100'
URL = 'https://www.ne.ch/sites/default/files/2026-01/SCCO_BarG_IS_2026.pdf'
M_POINTS = [1000, 2000, 3000, 4000, 5000, 6000, 7500, 10000, 15000, 20000, 30000, 50000]
FAM_NAME = 'replacement_G9'
CODE = 'G9'

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Neuchâtel impôt à la source sur les revenus acquis en compensation (Barème G9, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: 'Impôt à la source annuel'},
    'families': [
        {'name': FAM_NAME, 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'NE'}}},
    ],
    'range': [M_POINTS[0] * 12, M_POINTS[-1] * 12],
    'step': 1200,
    'edges': [],
}

INPUTS = {
    'prestation mensuelle brute moyenne (x12)': 'wages (CHF/an)',
    'canton': 'household.region (NE)',
}


def _load_rows():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src, encoding='utf-8') as f:
        lines = f.read().splitlines()
    rows = []
    for line in lines:
        if re.search(r'\bQ9\b', line):
            break
        m = re.match(r"^\s*(\d[\d']*)\s+(\d[\d']*)\s+(-|\d+\.\d{2})\s*$", line)
        if not m:
            continue
        lo = int(m.group(1).replace("'", ""))
        hi = int(m.group(2).replace("'", ""))
        rate = 0.0 if m.group(3) == '-' else float(m.group(3))
        rows.append((lo, hi, rate))
    return rows


def _lookup(rows, m_amt):
    for lo, hi, rate in rows:
        if lo <= m_amt <= hi:
            return rate
    raise ValueError(f'amount {m_amt} out of table range for {ID}')


def points():
    rows = _load_rows()
    pts = []
    for m_amt in M_POINTS:
        rate = _lookup(rows, m_amt)
        w = m_amt * 12
        tax = round(w * rate / 100.0, 2)
        case = {'age': 40, 'married': False, 'children': [], 'wages': w, 'household': {'region': 'NE'}}
        pts.append(F.pt(FAM_NAME, case, w, {HEAD: tax}, note=f'{CODE} m={m_amt} rate={rate:.2f}%'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
