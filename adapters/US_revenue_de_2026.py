"""United States (Delaware): Division of Revenue PIT-EST 2026 Tax Computation Schedule.
URL: https://revenuefiles.delaware.gov/2025/PITForms_Instructions/Instructions/PIT-EST_Instructions_2026-01.pdf
Statute: 30 Del. C. § 1102, § 1109, § 1110.
Fixed-point adapter. Source saved in raw/US_revenue_de_2026/source.txt.
2026 Delaware Declaration of Estimated Income Tax (Revised 11/10/25):
- Standard deduction: $3,250 (single/HOH/MFS), $6,500 (married filing jointly).
- Personal credits: $110 per federal exemption.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_revenue_de_2026'
URL = 'https://revenuefiles.delaware.gov/2025/PITForms_Instructions/Instructions/PIT-EST_Instructions_2026-01.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Delaware individual income tax 2026 (PIT-EST Tax Computation Schedule)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Delaware individual income tax',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'DE'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'DE'}}},
        {'name': 'married_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [{'age': 5}, {'age': 8}], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'DE'}}},
    ],
    'range': [5000, 200000],
    'step': 1000,
    'edges': [5250, 8250, 13250, 23250, 28250, 63250, 8500, 11500, 16500, 26500, 31500, 66500],
    'note': 'Official Delaware Division of Revenue 2026 PIT-EST Instructions Tax Computation Schedule (Revised 11/10/25).',
}

INPUTS = {
    'wages': 'annual gross income (USD)',
    'married': 'filing status: single ($3,250 std ded, 1 exemption) vs married ($6,500 std ded, 2 exemptions)',
    'children': 'dependents for $110 personal credit each',
}

EDGES_S = [5250, 8250, 13250, 23250, 28250, 63250]
EDGES_M = [8500, 11500, 16500, 26500, 31500, 66500]
INCOMES = [
    5000, 8250, 10000, 13250, 16500, 20000, 23250, 26500, 28250, 31500,
    40000, 50000, 60000, 63250, 66500, 80000, 100000, 125000, 150000, 200000,
]

def calc_de_tax(gross, married=False, n_children=0):
    std_ded = 6500.0 if married else 3250.0
    ti = max(0.0, gross - std_ded)
    if ti <= 2000.0:
        tax = 0.0
    elif ti <= 5000.0:
        tax = 0.022 * (ti - 2000.0)
    elif ti <= 10000.0:
        tax = 66.0 + 0.039 * (ti - 5000.0)
    elif ti <= 20000.0:
        tax = 261.0 + 0.048 * (ti - 10000.0)
    elif ti <= 25000.0:
        tax = 741.0 + 0.052 * (ti - 20000.0)
    elif ti <= 60000.0:
        tax = 1001.0 + 0.0555 * (ti - 25000.0)
    else:
        tax = 2943.0 + 0.066 * (ti - 60000.0)
    exemptions = (2 if married else 1) + n_children
    return max(0.0, round(tax - 110.0 * exemptions, 2))

def points():
    pts = []
    for inc in INCOMES:
        t = calc_de_tax(inc, married=False, n_children=0)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'DE'}}, inc, {'1100:@state': t}, EDGES_S))
    for inc in INCOMES:
        t = calc_de_tax(inc, married=True, n_children=0)
        pts.append(F.pt('married', {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'DE'}}, inc, {'1100:@state': t}, EDGES_M))
    for inc in INCOMES:
        t = calc_de_tax(inc, married=True, n_children=2)
        pts.append(F.pt('married_2c', {'wages': inc, 'age': 40, 'married': True, 'children': [{'age': 5}, {'age': 8}], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'DE'}}, inc, {'1100:@state': t}, EDGES_M))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    n_children = len(case.get('children', []))
    return {
        'outputs': {'1100:@state': calc_de_tax(w, married=married, n_children=n_children)},
        'raw_file': RAW_FILE,
    }

def snap(x):
    return int(round(x))
