"""Switzerland (Neuchâtel / NE): Neuchâtel impôt à la source sur le revenu d'activité lucrative (Barèmes A, B, C, H, 2026).
URL: https://www.ne.ch/sites/default/files/2026-01/SCCO_BarA-B-C-H_IS_2026.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobara/source.txt.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobara'
HEAD = '1100'
URL = 'https://www.ne.ch/sites/default/files/2026-01/SCCO_BarA-B-C-H_IS_2026.pdf'
ALL_COLS = [
    'A0', 'B0', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8',
    'C0', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8',
    'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'H7', 'H8',
]
M_POINTS = [1000, 2000, 3000, 4000, 5000, 6000, 7500, 10000, 15000, 20000, 30000, 50000]
COLS = [
    ('A0', 'single_A0', False, []),
    ('B0', 'married_1e_B0', True, []),
    ('B1', 'married_1e_1ch_B1', True, [10]),
    ('B2', 'married_1e_2ch_B2', True, [8, 12]),
    ('H1', 'single_1ch_H1', False, [10]),
    ('H2', 'single_2ch_H2', False, [8, 12]),
]

META = {
    'id': ID,
    'country': 'CH',
    'tax': "Neuchâtel impôt à la source sur le revenu d'activité lucrative (Barèmes A/B/H, 2026)",
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: 'Impôt à la source annuel'},
    'families': [
        {'name': 'single_A0', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'NE'}}},
        {'name': 'married_1e_B0', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'household': {'region': 'NE'}}},
        {'name': 'married_1e_1ch_B1', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [10], 'household': {'region': 'NE'}}},
        {'name': 'married_1e_2ch_B2', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'household': {'region': 'NE'}}},
        {'name': 'single_1ch_H1', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [10], 'household': {'region': 'NE'}}},
        {'name': 'single_2ch_H2', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8, 12], 'household': {'region': 'NE'}}},
    ],
    'range': [M_POINTS[0] * 12, M_POINTS[-1] * 12],
    'step': 1200,
    'edges': [],
}

INPUTS = {
    'revenu mensuel brut moyen (x12)': 'wages (CHF/an)',
    'canton': 'household.region (NE)',
    'situation de famille': 'married / children',
}


def _load_rows():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src, encoding='utf-8') as f:
        lines = f.read().splitlines()
    rows = []
    for line in lines:
        if 'L0' in line and 'M0' in line and 'Tranches de salaire' in line:
            break
        m = re.match(r"^\s*(\d[\d']*)\s+(\d[\d']*)\s+(.*)$", line)
        if not m:
            continue
        toks = m.group(3).split()
        if len(toks) != len(ALL_COLS):
            continue
        lo = int(m.group(1).replace("'", ""))
        hi = int(m.group(2).replace("'", ""))
        rates = {c: (0.0 if t == '-' else float(t)) for c, t in zip(ALL_COLS, toks)}
        rows.append((lo, hi, rates))
    return rows


def _lookup(rows, m_amt, code):
    for lo, hi, rates in rows:
        if lo <= m_amt <= hi:
            return rates[code]
    raise ValueError(f'amount {m_amt} out of table range for {ID} {code}')


def points():
    rows = _load_rows()
    pts = []
    for code, fam, married, children in COLS:
        for m_amt in M_POINTS:
            rate = _lookup(rows, m_amt, code)
            w = m_amt * 12
            tax = round(w * rate / 100.0, 2)
            case = {'age': 40, 'married': married, 'children': list(children), 'wages': w, 'household': {'region': 'NE'}}
            pts.append(F.pt(fam, case, w, {HEAD: tax}, note=f'{code} m={m_amt} rate={rate:.2f}%'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
