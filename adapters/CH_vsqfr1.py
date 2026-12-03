"""Switzerland (Valais / VS): Valais impôt à la source frontalier DE (Barème Q, compensation, max 4.5%, 2027).
URL: https://www.vs.ch/documents/d/scc/q_fr-1
Fixed-point adapter. Source saved once: raw/CH_vsqfr1/source.txt.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_vsqfr1'
HEAD = '1100:Impôt à la source frontalier DE'
URL = 'https://www.vs.ch/documents/d/scc/q_fr-1'
IS_DE_CAP = True
M_POINTS = [1000, 2000, 3000, 4000, 5000, 6000, 7500, 10000, 15000, 20000]
FAM_NAME = 'de_replacement_Q0'
CODE = 'Q0'

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Valais impôt à la source frontalier DE (Barème Q, compensation, max 4.5%, 2027)',
    'tax_year': '2027',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: 'Valais impôt à la source frontalier DE (Barème Q, compensation, max 4.5%, 2027)'},
    'families': [
        {'name': FAM_NAME, 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'VS'}}},
    ],
    'range': [M_POINTS[0] * 12, M_POINTS[-1] * 12],
    'step': 1200,
    'edges': [],
}

INPUTS = {
    'prestation mensuelle brute moyenne (x12)': 'wages (CHF/an)',
    'canton': 'household.region (VS)',
}


def _load_rows():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src, encoding='utf-8') as f:
        text = f.read()
    rows = []
    open_row = None
    pat_pair = re.compile(r'(\d{1,3}(?: \d{3})*|0)\s{2,}(\d{1,3}(?: \d{3})*)(?!,)(?:\s{2,}(\d+,\d{2}))?')
    for line in text.splitlines():
        if 'Valable' in line or 'Exemp' in line or 'Fr.' in line:
            continue
        found = list(pat_pair.finditer(line))
        if found:
            for m in found:
                lo = int(m.group(1).replace(' ', ''))
                hi = int(m.group(2).replace(' ', ''))
                if hi >= lo and (lo == 0 or hi - lo <= 5000):
                    rate = float(m.group(3).replace(',', '.')) if m.group(3) else 0.0
                    rows.append((lo, hi, rate))
        elif IS_DE_CAP:
            m2 = re.match(r'^\s*(\d{1,3}(?: \d{3})*)\s{3,}(\d+,\d{2})\s*$', line)
            if m2 and rows:
                open_row = (int(m2.group(1).replace(' ', '')), float(m2.group(2).replace(',', '.')))
    rows.sort()
    return rows, open_row


def _lookup(rows, open_row, m_amt):
    for lo, hi, rate in rows:
        if lo <= m_amt <= hi:
            return rate
    if open_row and m_amt >= open_row[0]:
        return open_row[1]
    raise ValueError(f'amount {m_amt} out of table range for {ID}')


def points():
    rows, open_row = _load_rows()
    pts = []
    for m_amt in M_POINTS:
        rate = _lookup(rows, open_row, m_amt)
        w = m_amt * 12
        tax = round(w * rate / 100.0, 2)
        case = {'age': 40, 'married': False, 'children': [], 'wages': w, 'household': {'region': 'VS'}}
        pts.append(F.pt(FAM_NAME, case, w, {HEAD: tax}, note=f'{CODE} m={m_amt} rate={rate:.2f}%'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
