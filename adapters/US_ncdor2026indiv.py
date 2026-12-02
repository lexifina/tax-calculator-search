"""United States (North Carolina): NCDOR 2026 Individual Income Tax Estimator Worksheet.
URL: https://www.ncdor.gov/taxes-forms/individual-income-tax/estimated-income-tax/2026-individual-income-tax-estimator-worksheet
Fixed-point adapter. Sources saved in raw/US_ncdor2026indiv/.
"""
from decimal import Decimal, ROUND_HALF_UP
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_ncdor2026indiv'
URL = 'https://www.ncdor.gov/taxes-forms/individual-income-tax/estimated-income-tax/2026-individual-income-tax-estimator-worksheet'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'North Carolina individual income tax (2026 Estimator Worksheet)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'North Carolina income tax [1100]',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'NC'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'NC'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'NC'}}},
    ],
    'range': [10000, 300000],
    'step': 1000,
    'edges': [12750, 19125, 25500, 30000, 40000, 45000, 60000, 75000, 80000, 90000, 100000, 105000, 120000, 140000],
    'note': 'NCDOR 2026 Estimator Worksheet (SL 2023-134 3.99% rate) + NC Standard Deduction + G.S. 105-153.5(a1) Child Deduction.',
}

INPUTS = {
    'wages': 'Federal Adjusted Gross Income (AGI)',
    'married': 'Single ($12,750 std ded) vs Married Filing Jointly ($25,500 std ded)',
    'children': 'Head of Household ($19,125 std ded) + NC Child Deduction per child by AGI bracket',
}

INCOMES = [
    10000, 12750, 19125, 25500, 30000, 40000, 45000, 50000, 60000, 75000,
    80000, 90000, 100000, 105000, 120000, 140000, 150000, 200000, 300000,
]

_CHILD_DED_MFJ = [
    (40000, 3000), (60000, 2500), (80000, 2000),
    (100000, 1500), (120000, 1000), (140000, 500),
]
_CHILD_DED_HOH = [
    (30000, 3000), (45000, 2500), (60000, 2000),
    (75000, 1500), (90000, 1000), (105000, 500),
]
_CHILD_DED_SINGLE = [
    (20000, 3000), (30000, 2500), (40000, 2000),
    (50000, 1500), (60000, 1000), (70000, 500),
]


def _round_half_up(val):
    return float(Decimal(str(round(val, 6))).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def _child_ded_per_child(agi, table):
    for cap, amt in table:
        if agi <= cap:
            return amt
    return 0


def calc_nc_tax(agi, status, n_children):
    if status == 'single':
        std_ded = 12750
        cded = _child_ded_per_child(agi, _CHILD_DED_SINGLE)
    elif status == 'married_no_earner_2c':
        std_ded = 25500
        cded = _child_ded_per_child(agi, _CHILD_DED_MFJ)
    else:  # hoh_1c
        std_ded = 19125
        cded = _child_ded_per_child(agi, _CHILD_DED_HOH)
    taxable = max(0.0, agi - std_ded - n_children * cded)
    return _round_half_up(taxable * 0.0399)


def points():
    pts = []
    for fam in META['families']:
        fname = fam['name']
        n_c = len(fam['case']['children'])
        for w in INCOMES:
            c = dict(fam['case'])
            c['wages'] = w
            t = calc_nc_tax(w, fname, n_c)
            pts.append(F.pt(fname, c, w, {'1100:@state': t}, META['edges']))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.txt')


def run(case):
    return _fixed_runner(case)


def snap(x):
    return float(x)
