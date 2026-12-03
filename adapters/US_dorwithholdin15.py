"""United States (Missouri): DOR 2027 Bi-Weekly Income Tax Withholding Table.
URL: https://dor.mo.gov/forms/Withholding%20Table%20-%20Bi-Weekly_2027.pdf
Fixed-point adapter. Source saved in raw/US_dorwithholdin15/source.txt.
"""
from decimal import Decimal, ROUND_HALF_UP
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorwithholdin15'
URL = 'https://dor.mo.gov/forms/Withholding Table - Bi-Weekly_2027.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Missouri income tax withholding (2027 Bi-Weekly Table)',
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
    'edges': [18590, 26780, 35360, 65000],
    'note': 'MO DOR 2027 Bi-Weekly Withholding Table (Updated 11/17/2026): bracket table up to $2,500/bi-weekly + 4.70% excess, annualized x26.',
}

INPUTS = {
    'wages': 'annual gross wages (converted to bi-weekly pay period = wages / 26)',
    'married': 'Single (col 1) vs Married Filing Combined - Spouse Doesn\'t Work (col 3)',
    'children': 'Head of Household (col 2, unmarried with child)',
}

INCOMES = [
    10000, 15000, 18590, 20000, 26780, 30000, 35360, 40000, 50000,
    65000, 75000, 100000, 150000, 200000, 300000,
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
    assert len(rows) == 120 and rows[0][0] == 0 and rows[-1][1] == 2500, f'unexpected MO table rows: {len(rows)}'
    assert excess is not None and excess[0] == 2500, f'unexpected MO excess row: {excess}'
    _TABLE_CACHE = (rows, excess)
    return _TABLE_CACHE


def calc_mo_withholding(gross, status_idx):
    rows, excess = _load_table()
    bw = gross / 26.0
    if bw >= excess[0]:
        base = excess[1][status_idx]
        bw_tax = _round_half_up(base + 0.047 * (bw - excess[0]))
    else:
        bw_tax = 0
        for lo, hi, vals in rows:
            if lo <= bw < hi:
                bw_tax = vals[status_idx]
                break
    return float(bw_tax * 26)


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
