"""United States (Mississippi): Department of Revenue Pub 89-700-25-1 (Tax Year 2026).
URL: https://www.dor.ms.gov/sites/default/files/tax-forms/business/89700251revised1.13.2026.pdf
Fixed-point adapter. Source saved in raw/US_ms_2026/source.txt.
"""
from decimal import Decimal, ROUND_HALF_UP
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_ms_2026'
URL = 'https://www.dor.ms.gov/sites/default/files/tax-forms/business/89700251revised1.13.2026.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Mississippi income tax withholding (Tax Year 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Mississippi income tax [1100]',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'MS'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'MS'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'MS'}}},
    ],
    'range': [5000, 300000],
    'step': 1000,
    'edges': [18300, 22900, 29600],
    'note': 'MS DOR Pub 89-700-25-1 (rev 1.13.2026) Tax Year 2026: 0% on first $10,000 taxable, 4.0% above $10,000.',
}

INPUTS = {
    'wages': 'annual gross wages',
    'married': 'Single ($6,000 ex, $2,300 std ded) vs Married ($12,000 ex, $4,600 std ded) vs HOH ($9,500 ex, $3,400 std ded)',
    'children': '$1,500 per dependent (for HOH, first dependent is included in $9,500)',
}

EDGES_SINGLE = [18300]
EDGES_MARRIED = [29600]
EDGES_HOH = [22900]

INCOMES = [
    5000, 10000, 15000, 18300, 20000, 22900, 25000, 29600, 35000,
    50000, 60000, 75000, 100000, 150000, 200000, 300000,
]


def _round_half_up(val):
    return float(Decimal(str(round(val, 4))).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def calc_ms_withholding(gross, married=False, children=0):
    if married:
        ex, std_ded = 12000.0 + 1500.0 * children, 4600.0
    elif children > 0:
        ex, std_ded = 9500.0 + 1500.0 * max(0, children - 1), 3400.0
    else:
        ex, std_ded = 6000.0, 2300.0
    taxable = max(0.0, gross - std_ded - ex)
    tax = max(0.0, taxable - 10000.0) * 0.04
    return _round_half_up(tax)


def points():
    pts = []
    for inc in INCOMES:
        t = calc_ms_withholding(inc, married=False, children=0)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'MS'}}, inc, {'1100:@state': t}, EDGES_SINGLE))
    for inc in INCOMES:
        t = calc_ms_withholding(inc, married=True, children=2)
        pts.append(F.pt('married_no_earner_2c', {'wages': inc, 'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'MS'}}, inc, {'1100:@state': t}, EDGES_MARRIED))
    for inc in INCOMES:
        t = calc_ms_withholding(inc, married=False, children=1)
        pts.append(F.pt('hoh_1c', {'wages': inc, 'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'MS'}}, inc, {'1100:@state': t}, EDGES_HOH))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.txt')


def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    children = len(case.get('children') or [])
    t = calc_ms_withholding(w, married=married, children=children)
    return {'outputs': {'1100:@state': t}, 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
