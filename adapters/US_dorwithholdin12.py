"""United States (Missouri): DOR 2026 Semi-Monthly Income Tax Withholding Table.
URL: https://dor.mo.gov/forms/Withholding%20Table%20Semi-Month_2026.pdf
Fixed-point adapter. Source saved in raw/US_dorwithholdin12/source.txt.
"""
from decimal import Decimal, ROUND_HALF_UP
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorwithholdin12'
URL = 'https://dor.mo.gov/forms/Withholding%20Table%20Semi-Month_2026.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Missouri income tax withholding (2026 Semi-Monthly Table)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Missouri income tax [1100]',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'MO'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'MO'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'MO'}}},
    ],
    'range': [10000, 300000],
    'step': 1000,
    'edges': [17880, 25560, 34080, 61800],
    'note': 'MO DOR 2026 Semi-Monthly Withholding Table (Updated 11/01/2025): bracket table up to $2,575/period + 4.70% excess, annualized x24.',
}

INPUTS = {
    'wages': 'annual gross wages (converted to semi-monthly pay period = wages / 24)',
    'married': 'Single (col 1) vs Married Filing Combined - Spouse Does Not Work (col 3)',
    'children': 'Head of Household (col 2, unmarried with child)',
}

INCOMES = [
    10000, 15000, 17880, 20000, 25560, 30000, 34080, 40000, 50000, 60000,
    61800, 75000, 100000, 150000, 200000, 300000,
]

_ROWS_CACHE = None


def _round_half_up(val):
    return int(Decimal(str(round(val, 6))).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def _load_table():
    global _ROWS_CACHE
    if _ROWS_CACHE is not None:
        return _ROWS_CACHE
    rows = []
    pat = re.compile(r'^\s*([\d,]+)\s+([\d,]+)\s+(\d+)\s+(\d+)\s+(\d+)\s*$')
    with open(RAW_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            m = pat.match(line)
            if m:
                lo = int(m.group(1).replace(',', ''))
                hi = int(m.group(2).replace(',', ''))
                s = int(m.group(3))
                h = int(m.group(4))
                mj = int(m.group(5))
                rows.append((lo, hi, (s, h, mj)))
    assert len(rows) > 100 and rows[0][0] == 0 and rows[-1][1] == 2575, f'unexpected MO table rows: {len(rows)}'
    _ROWS_CACHE = rows
    return rows


def calc_mo_withholding(gross, status_idx):
    rows = _load_table()
    sm = gross / 24.0
    if sm >= 2575.0:
        base = rows[-1][2][status_idx]
        sm_tax = _round_half_up(base + 0.047 * (sm - 2575.0))
    else:
        sm_tax = 0
        for lo, hi, vals in rows:
            if lo <= sm < hi:
                sm_tax = vals[status_idx]
                break
    return float(sm_tax * 24)


def points():
    pts = []
    for fam in META['families']:
        fname = fam['name']
        if fname == 'single':
            sidx = 0
        elif fname == 'hoh_1c':
            sidx = 1
        else:
            sidx = 2
        for w in INCOMES:
            c = dict(fam['case'])
            c['wages'] = w
            t = calc_mo_withholding(w, sidx)
            pts.append(F.pt(fname, c, w, {'1100:@state': t}, META['edges']))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.txt')


def run(case):
    return _fixed_runner(case)


def snap(x):
    return float(x)
