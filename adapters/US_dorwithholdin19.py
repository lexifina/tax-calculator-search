"""United States (Missouri): DOR 2027 Semi-Monthly Income Tax Withholding Table.
URL: https://dor.mo.gov/forms/Withholding%20Table%20Semi-Month_2027.pdf
Fixed-point adapter. Source saved in raw/US_dorwithholdin19/source.txt.
"""
from decimal import Decimal, ROUND_HALF_UP
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorwithholdin19'
URL = 'https://dor.mo.gov/forms/Withholding Table Semi-Month_2027.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Missouri income tax withholding (2027 Semi-Monthly Table)',
    'tax_year': '2027',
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
    'edges': [18600, 26880, 35160, 61440],
    'note': 'MO DOR 2027 Semi-Monthly Withholding Table (Updated 11/17/2026): bracket table up to $2,560/period + 4.70% excess, annualized x24.',
}

INPUTS = {
    'wages': 'annual gross wages (converted to semi-monthly pay period = wages / 24)',
    'married': 'Single (col 1) vs Married Filing Combined - Spouse Doesn\'t Work (col 3)',
    'children': 'Head of Household (col 2, unmarried with child)',
}

INCOMES = [
    10000, 15000, 18600, 20000, 26880, 30000, 35160, 40000, 50000,
    61440, 75000, 100000, 150000, 200000, 300000,
]

_TABLE_CACHE = None


def _round_half_up(val):
    return int(Decimal(str(round(val, 6))).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def _load_table():
    global _TABLE_CACHE
    if _TABLE_CACHE is not None:
        return _TABLE_CACHE
    rows = []
    excess = None
    pat = re.compile(r'^\s*([\d,]+)\s+([\d,]+)\s+(\d+)\s+(\d+)\s+(\d+)\s*$')
    pat_over = re.compile(r'^\s*([\d,]+)\s+AND OVER\s+(\d+)\s+(\d+)\s+(\d+)\s*$')
    with open(RAW_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            m = pat.match(line)
            if m:
                lo = int(m.group(1).replace(',', ''))
                hi = int(m.group(2).replace(',', ''))
                vals = (int(m.group(3)), int(m.group(4)), int(m.group(5)))
                rows.append((lo, hi, vals))
            m2 = pat_over.match(line)
            if m2:
                excess = (int(m2.group(1).replace(',', '')),
                          (int(m2.group(2)), int(m2.group(3)), int(m2.group(4))))
    assert len(rows) == 120 and rows[0][0] == 0 and rows[-1][1] == 2560, f'unexpected MO table rows: {len(rows)}'
    assert excess is not None and excess[0] == 2560, f'unexpected MO excess row: {excess}'
    _TABLE_CACHE = (rows, excess)
    return _TABLE_CACHE


def calc_mo_withholding(gross, status_idx):
    rows, excess = _load_table()
    sm = gross / 24.0
    if sm >= excess[0]:
        base = excess[1][status_idx]
        sm_tax = _round_half_up(base + 0.047 * (sm - excess[0]))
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
