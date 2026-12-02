"""United States (Virginia): Department of Taxation Employer Withholding Tables and Formula.
URL: https://www.tax.virginia.gov/sites/default/files/vatax-pdf/employer-withholding-tables.pdf
Statute: Code of Virginia § 58.1-461, § 58.1-462.
Fixed-point adapter. Source saved in raw/US_taxemployerw3/source.txt.
Effective for wages paid after April 1, 2024 (for Taxable Year 2024 and after filers).
Standard deduction: $8,500 for withholding formula.
Exemptions: $930 each (E1 personal & dependent), $800 each (E2 age 65+ & blind).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_taxemployerw3'
URL = 'https://www.tax.virginia.gov/sites/default/files/vatax-pdf/employer-withholding-tables.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Virginia state income tax withholding tables and formula (effective April 1, 2024)',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Virginia state income tax withholding (annualized)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'VA'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'VA'}}},
    ],
    'range': [5000, 200000],
    'step': 1000,
    'edges': [9430, 10360, 12430, 13360, 14430, 15360, 26430, 27360],
    'note': 'Official Virginia Department of Taxation Employer Withholding Tables and Formula (effective April 1, 2024).',
}

INPUTS = {
    'wages': 'annual gross wages (G x P)',
    'married': 'filing status: single (1 personal exemption) vs married (2 personal exemptions)',
}

EDGES_SINGLE = [9430, 12430, 14430, 26430]
EDGES_MARRIED = [10360, 13360, 15360, 27360]

INCOMES = [
    5000, 8000, 9430, 10000, 10360, 12000, 12430, 13360, 14430, 15360,
    18000, 20000, 25000, 26430, 27360, 30000, 40000, 50000, 59424, 75000,
]

def calc_va_withholding(gross, e1=1, e2=0):
    t = gross - (8500.0 + e1 * 930.0 + e2 * 800.0)
    if t <= 0:
        return 0.0
    if t <= 3000.0:
        return round(0.02 * t)
    elif t <= 5000.0:
        return round(60.0 + 0.03 * (t - 3000.0))
    elif t <= 17000.0:
        return round(120.0 + 0.05 * (t - 5000.0))
    else:
        return round(720.0 + 0.0575 * (t - 17000.0))

def points():
    pts = []
    # Single (E1=1, E2=0)
    for inc in INCOMES:
        tax = calc_va_withholding(inc, e1=1, e2=0)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'VA'}}, inc, {'1100:@state': float(tax)}, EDGES_SINGLE))
    # Married (E1=2, E2=0)
    for inc in INCOMES:
        tax = calc_va_withholding(inc, e1=2, e2=0)
        pts.append(F.pt('married', {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'VA'}}, inc, {'1100:@state': float(tax)}, EDGES_MARRIED))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    children = len(case.get('children', []))
    age = case.get('age', 40)
    e1 = (2 if married else 1) + children
    e2 = (1 if age >= 65 else 0) + (1 if married and case.get('spouse', {}).get('age', 40) >= 65 else 0)
    tax = calc_va_withholding(w, e1=e1, e2=e2)
    return {
        'outputs': {'1100:@state': float(tax)},
        'raw_file': RAW_FILE,
    }

def snap(x):
    return int(round(x))
