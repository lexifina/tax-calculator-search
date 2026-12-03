"""Switzerland (Valais / VS): Valais impôt à la source frontalier DE (Barème L et M, max 4.5%, 2027).
URL: https://www.vs.ch/documents/d/scc/lm_fr-1
Fixed-point adapter. Source saved once: raw/CH_vslmfr1/source.txt.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_vslmfr1'
HEAD = '1100:Impôt à la source frontalier DE'
URL = 'https://www.vs.ch/documents/d/scc/lm_fr-1'
IS_DE_CAP = True
M_POINTS = [1000, 2000, 3000, 4000, 5000, 6000, 7500, 10000, 15000, 20000]
COLS = [('L0', 'de_single_L0', False, []), ('M0', 'de_married_1e_M0', True, []), ('M1', 'de_married_1e_1ch_M1', True, [10]), ('M2', 'de_married_1e_2ch_M2', True, [8, 12])]

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Valais impôt à la source frontalier DE (Barème L et M, max 4.5%, 2027)',
    'tax_year': '2027',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: 'Valais impôt à la source frontalier DE (Barème L et M, max 4.5%, 2027)'},
    'families': [
        {'name': 'de_single_L0', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'VS'}}},
        {'name': 'de_married_1e_M0', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'household': {'region': 'VS'}}},
        {'name': 'de_married_1e_1ch_M1', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [10], 'household': {'region': 'VS'}}},
        {'name': 'de_married_1e_2ch_M2', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'household': {'region': 'VS'}}},
    ],
    'range': [M_POINTS[0] * 12, M_POINTS[-1] * 12],
    'step': 1200,
    'edges': [],
}

INPUTS = {
    'revenu mensuel brut moyen (x12)': 'wages (CHF/an)',
    'canton': 'household.region (VS)',
    'situation de famille': 'married / children',
}


def _load_rows():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src, encoding='utf-8') as f:
        lines = f.read().splitlines()
    col_x = {}
    rows = []
    open_row = None
    want = [c[0] for c in COLS]
    for line in lines:
        if not col_x and all(re.search(r'(?<!\w)' + re.escape(code) + r'(?!\w)', line) for code in want):
            for code in want:
                m = re.search(r'(?<!\w)' + re.escape(code) + r'(?!\w)', line)
                col_x[code] = (m.start() + m.end()) / 2.0
            continue
        if not col_x:
            continue
        m = re.match(r'^\s*(\d{1,3}(?: \d{3})*|0)\s{2,}(\d{1,3}(?: \d{3})*)(?!,)(.*)$', line)
        if m:
            lo = int(m.group(1).replace(' ', ''))
            hi = int(m.group(2).replace(' ', ''))
            rest_start = m.start(3)
            rates = {c: 0.0 for c in want}
            for rm in re.finditer(r'\d+,\d{2}', m.group(3)):
                cx = rest_start + (rm.start() + rm.end()) / 2.0
                best = min(col_x, key=lambda c: abs(col_x[c] - cx))
                if abs(col_x[best] - cx) <= 7.0:
                    rates[best] = float(rm.group(0).replace(',', '.'))
            rows.append((lo, hi, rates))
        elif IS_DE_CAP:
            m2 = re.match(r'^\s*(\d{1,3}(?: \d{3})*)\s{3,}(\d+,\d{2}.*)', line)
            if m2 and rows:
                lo = int(m2.group(1).replace(' ', ''))
                rest_start = m2.start(2)
                rates = {c: 4.50 for c in want}
                for rm in re.finditer(r'\d+,\d{2}', m2.group(2)):
                    cx = rest_start + (rm.start() + rm.end()) / 2.0
                    best = min(col_x, key=lambda c: abs(col_x[c] - cx))
                    if abs(col_x[best] - cx) <= 7.0:
                        rates[best] = float(rm.group(0).replace(',', '.'))
                open_row = (lo, rates)
    return rows, open_row


def _lookup(rows, open_row, m_amt, code):
    for lo, hi, rates in rows:
        if lo <= m_amt <= hi:
            return rates[code]
    if open_row and m_amt >= open_row[0]:
        return open_row[1][code]
    raise ValueError(f'amount {m_amt} out of table range for {ID} {code}')


def points():
    rows, open_row = _load_rows()
    pts = []
    for code, fam, married, children in COLS:
        for m_amt in M_POINTS:
            rate = _lookup(rows, open_row, m_amt, code)
            w = m_amt * 12
            tax = round(w * rate / 100.0, 2)
            case = {'age': 40, 'married': married, 'children': list(children), 'wages': w, 'household': {'region': 'VS'}}
            pts.append(F.pt(fam, case, w, {HEAD: tax}, note=f'{code} m={m_amt} rate={rate:.2f}%'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
