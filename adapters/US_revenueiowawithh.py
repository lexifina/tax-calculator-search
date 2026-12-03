"""United States (Iowa): Department of Revenue Individual Income Tax Withholding Formula (2027).
URL: https://revenue.iowa.gov/media/61/download?inline
(Linked from https://revenue.iowa.gov/taxes/tax-guidance/withholding-tax/iowa-withholding-tax-information)
Effective January 1, 2027 (Released November 2026).
Fixed-point adapter. Source saved in raw/US_revenueiowawithh/source.txt.

Annual deduction D (2024-2027 IA W-4):
  - Single / Other: $13,400.00
  - Head of Household: $20,125.00
  - Married Filing Jointly (spouse no earned income): $26,800.00
Flat rate R: 3.80% (0.038).
Allowance W: $40 per personal/dependent allowance (P = 1 annually).
  - Cross-check with PDF Example 4 (Monthly $5,000 Other, D=$1,116.67, A=$40):
    T1 = 3883.33, T2 = 147.57, T3 = 147.57 - 3.33 = 144.23/mo.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_revenueiowawithh'
URL = 'https://revenue.iowa.gov/media/61/download?inline'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Iowa individual income tax withholding formula (Effective Jan 1, 2027)',
    'tax_year': '2027',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Iowa state income tax withholding (annualized, 2027 formula)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'IA'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'IA'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'IA'}}},
    ],
    'range': [5000, 300000],
    'step': 1000,
    'edges': [13400, 14453, 20125, 22230, 26800, 31011],
    'note': 'Iowa Department of Revenue Individual Income Tax Withholding Formula, Effective January 1, 2027 (Released November 2026). Swept against 2026 model.',
}

INPUTS = {
    'wages': 'annual gross wages (G, P = 1)',
    'married': 'Single/Other ($13,400 ded) vs MFJ spouse no earned income ($26,800 ded) vs HOH ($20,125 ded)',
    'children': '$40 personal/dependent allowance per person',
}

EDGES_SINGLE = [13400, 14453]
EDGES_MARRIED = [26800, 31011]
EDGES_HOH = [20125, 22230]

INCOMES = [
    5000, 10000, 13400, 14453, 18000, 20125, 22230, 25000, 26800, 31011,
    35000, 50000, 60000, 75000, 100000, 150000, 200000, 300000,
]


def calc_ia_2027_withholding(gross, married=False, children=0, age=40, sp_age=40):
    if married:
        d = 26800.0
        allowances = 2 + children + (1 if age >= 65 else 0) + (1 if sp_age >= 65 else 0)
    elif children > 0:
        d = 20125.0
        allowances = 1 + children + (1 if age >= 65 else 0)
    else:
        d = 13400.0
        allowances = 1 + (1 if age >= 65 else 0)
    t1 = max(0.0, gross - d)
    t2 = t1 * 0.038
    t3 = max(0.0, t2 - allowances * 40.0)
    return round(t3)


def points():
    pts = []
    for inc in INCOMES:
        t = calc_ia_2027_withholding(inc, married=False, children=0)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'IA'}}, inc, {'1100:@state': float(t)}, EDGES_SINGLE))
    for inc in INCOMES:
        t = calc_ia_2027_withholding(inc, married=True, children=2)
        pts.append(F.pt('married_no_earner_2c', {'wages': inc, 'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'IA'}}, inc, {'1100:@state': float(t)}, EDGES_MARRIED))
    for inc in INCOMES:
        t = calc_ia_2027_withholding(inc, married=False, children=1)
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
    t = calc_ia_2027_withholding(w, married=married, children=children, age=age, sp_age=sp_age)
    return {'outputs': {'1100:@state': float(t)}, 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
