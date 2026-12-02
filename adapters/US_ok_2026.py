"""United States (Oklahoma): Tax Commission 2026 Withholding Tables (Percentage Method, Annual).
URL: https://oklahoma.gov/content/dam/ok/en/tax/documents/resources/publications/businesses/withholding-tables/WHTables-2026.pdf
Fixed-point adapter. Source saved in raw/US_ok_2026/source.txt.
"""
from decimal import Decimal, ROUND_HALF_UP
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_ok_2026'
URL = 'https://oklahoma.gov/content/dam/ok/en/tax/documents/resources/publications/businesses/withholding-tables/WHTables-2026.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Oklahoma income tax withholding (2026 Table 7 Annual)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Oklahoma income tax [1100]',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'OK'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'OK'}}},
    ],
    'range': [5000, 300000],
    'step': 1000,
    'edges': [11100, 12250, 14550, 24200, 26500, 31100],
    'note': 'OK Tax Commission 2026 Withholding Tables (WHTables-2026.pdf, Effective Jan 1, 2026): $1,000/allowance + Table 7A/7B.',
}

INPUTS = {
    'wages': 'annual gross wages',
    'married': 'Single (Table 7A) vs Married (Table 7B)',
    'children': '$1,000 withholding allowance per person (1 + spouse + children)',
}

EDGES_SINGLE = [11100, 12250, 14550]
EDGES_MARRIED = [24200, 26500, 31100]

INCOMES = [
    5000, 10000, 11100, 12250, 14550, 18000, 20000, 24200, 26500, 31100,
    35000, 50000, 60000, 75000, 100000, 150000, 200000, 300000,
]


def _round_half_up(val):
    return float(Decimal(str(round(val, 4))).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def calc_ok_withholding(gross, married=False, children=0):
    allowances = (2 if married else 1) + children
    net = max(0.0, gross - 1000.0 * allowances)
    if married:
        if net <= 20200.0:
            tax = 0.0
        elif net <= 22500.0:
            tax = (net - 20200.0) * 0.025
        elif net <= 27100.0:
            tax = 57.50 + (net - 22500.0) * 0.035
        else:
            tax = 218.50 + (net - 27100.0) * 0.045
    else:
        if net <= 10100.0:
            tax = 0.0
        elif net <= 11250.0:
            tax = (net - 10100.0) * 0.025
        elif net <= 13550.0:
            tax = 28.75 + (net - 11250.0) * 0.035
        else:
            tax = 109.25 + (net - 13550.0) * 0.045
    return _round_half_up(tax)


def points():
    pts = []
    for inc in INCOMES:
        t = calc_ok_withholding(inc, married=False, children=0)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'OK'}}, inc, {'1100:@state': t}, EDGES_SINGLE))
    for inc in INCOMES:
        t = calc_ok_withholding(inc, married=True, children=2)
        pts.append(F.pt('married_no_earner_2c', {'wages': inc, 'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'OK'}}, inc, {'1100:@state': t}, EDGES_MARRIED))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.txt')


def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    children = len(case.get('children') or [])
    t = calc_ok_withholding(w, married=married, children=children)
    return {'outputs': {'1100:@state': t}, 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
