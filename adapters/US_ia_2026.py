"""United States (Iowa): Department of Revenue Individual Income Tax Withholding Formula (2026).
URL: https://revenue.iowa.gov/media/53/download?inline
Effective January 1, 2026 (Released November 2025).
Fixed-point adapter. Source saved in raw/US_ia_2026/source.txt.
Annual deduction D: $13,000 (Single/Other), $19,500 (Head of Household), $26,000 (MFJ no-earning spouse).
Flat rate R: 3.80% (0.038).
Allowance W: $40 per personal/dependent allowance (P = 1 annually).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_ia_2026'
URL = 'https://revenue.iowa.gov/media/53/download?inline'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Iowa individual income tax withholding formula (Effective Jan 1, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Iowa state income tax withholding (annualized)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'IA'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'IA'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'IA'}}},
    ],
    'range': [5000, 300000],
    'step': 1000,
    'edges': [13000, 14053, 19500, 21606, 26000, 30211],
    'note': 'Iowa Department of Revenue Individual Income Tax Withholding Formula, Effective January 1, 2026 (Released November 2025).',
}

INPUTS = {
    'wages': 'annual gross wages (G, P = 1)',
    'married': 'Single/Other ($13,000 ded) vs MFJ spouse no earned income ($26,000 ded) vs HOH ($19,500 ded)',
    'children': '$40 personal/dependent allowance per person',
}

EDGES_SINGLE = [13000, 14053]
EDGES_MARRIED = [26000, 30211]
EDGES_HOH = [19500, 21606]

INCOMES = [
    5000, 10000, 13000, 14053, 18000, 19500, 21606, 25000, 26000, 30211,
    35000, 50000, 60000, 75000, 100000, 150000, 200000, 300000,
]

def calc_ia_withholding(gross, married=False, children=0, age=40, sp_age=40):
    if married:
        d = 26000.0
        allowances = 2 + children + (1 if age >= 65 else 0) + (1 if sp_age >= 65 else 0)
    elif children > 0:
        d = 19500.0
        allowances = 1 + children + (1 if age >= 65 else 0)
    else:
        d = 13000.0
        allowances = 1 + (1 if age >= 65 else 0)
    t1 = max(0.0, gross - d)
    t2 = t1 * 0.038
    t3 = max(0.0, t2 - allowances * 40.0)
    return round(t3)

def points():
    pts = []
    for inc in INCOMES:
        t = calc_ia_withholding(inc, married=False, children=0)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'IA'}}, inc, {'1100:@state': float(t)}, EDGES_SINGLE))
    for inc in INCOMES:
        t = calc_ia_withholding(inc, married=True, children=2)
        pts.append(F.pt('married_no_earner_2c', {'wages': inc, 'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'IA'}}, inc, {'1100:@state': float(t)}, EDGES_MARRIED))
    for inc in INCOMES:
        t = calc_ia_withholding(inc, married=False, children=1)
        pts.append(F.pt('hoh_1c', {'wages': inc, 'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'IA'}}, inc, {'1100:@state': float(t)}, EDGES_HOH))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    children = len(case.get('children') or [])
    age = int(case.get('age', 40))
    sp_age = int((case.get('spouse') or {}).get('age', 40))
    t = calc_ia_withholding(w, married=married, children=children, age=age, sp_age=sp_age)
    return {'outputs': {'1100:@state': float(t)}, 'raw_file': RAW_FILE}

def snap(x):
    return int(round(x))
