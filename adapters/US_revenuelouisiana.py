"""Louisiana Department of Revenue: Income Tax Withholding Tables (LAC 61:I.1501).
URL: https://revenue.louisiana.gov/tax-professionals/general-resources/louisiana-withholding-tax-tables/
Official publication: Louisiana Income Tax Withholding Tables (LR 44, LAC 61:I.1501).
Held locally at raw/US_revenuelouisiana/source.txt.
Fixed-point adapter.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_revenuelouisiana'
URL = 'https://revenue.louisiana.gov/tax-professionals/general-resources/louisiana-withholding-tax-tables/'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Louisiana wage withholding tax tables (LAC 61:I.1501)',
    'tax_year': '2018',
    'model_year': 2018,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Louisiana state income tax withholding (annual, LAC 61:I.1501)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'LA'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'LA'}}},
        {'name': 'married_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [7, 10], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'LA'}}},
    ],
    'range': [5000, 120000],
    'step': 400,
    'edges': [12500, 25000, 50000, 100000],
    'note': 'Official Louisiana Department of Revenue Income Tax Withholding Tables (LAC 61:I.1501, effective February 16, 2018).',
}

INPUTS = {
    'wages': 'annual wages / salary',
    'married': 'filing status (single=1 exemption, married=2 exemptions)',
    'children': 'dependency credits',
}

# Representative wage points matching midpoints of table brackets
_WAGES = [
    5100, 7500, 10300, 12700, 15100, 17900, 22700, 29900, 45100, 60300, 80300, 99500, 105000,
]

def _calc_la_withholding(S, married=False, children=0):
    """LAC 61:I.1501 Section D Annual Withholding Formula."""
    if married:
        X = 2
        Y = children
        A = 0.021 * min(25000, X * 4500 + Y * 1000)
        B = 0.0175 * max(0, X * 4500 + Y * 1000 - 25000)
        if S <= 25000:
            tax = 0.022 * S
        elif S <= 100000:
            tax = 0.022 * S + 0.0175 * (S - 25000)
        else:
            tax = 0.022 * S + 0.0175 * (S - 25000) + 0.0169 * (S - 100000)
    else:
        X = 1
        Y = children
        A = 0.021 * min(12500, X * 4500 + Y * 1000)
        B = 0.018 * max(0, X * 4500 + Y * 1000 - 12500)
        if S <= 12500:
            tax = 0.021 * S
        elif S <= 50000:
            tax = 0.021 * S + 0.018 * (S - 12500)
        else:
            tax = 0.021 * S + 0.018 * (S - 12500) + 0.0165 * (S - 50000)
    W = max(0.0, round(tax - (A + B), 2))
    return W

def points():
    pts = []
    # 1. Single (1 personal exemption, 0 dependents)
    for w in _WAGES:
        tax = _calc_la_withholding(w, married=False, children=0)
        pts.append(F.pt('single', {'wages': w, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'LA'}}, w, {'1100:@state': float(tax)}, [12500, 50000]))
    # 2. Married (2 personal exemptions, 0 dependents)
    for w in _WAGES:
        tax = _calc_la_withholding(w, married=True, children=0)
        pts.append(F.pt('married', {'wages': w, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'LA'}}, w, {'1100:@state': float(tax)}, [25000, 100000]))
    # 3. Married with 2 dependents (2 personal exemptions, 2 dependents)
    for w in _WAGES:
        tax = _calc_la_withholding(w, married=True, children=2)
        pts.append(F.pt('married_2c', {'wages': w, 'age': 40, 'married': True, 'children': [7, 10], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'LA'}}, w, {'1100:@state': float(tax)}, [25000, 100000]))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    wages = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    children = len(case.get('children', []))
    withholding = _calc_la_withholding(wages, married=married, children=children)
    return {
        'outputs': {
            '1100:@state': withholding,
        },
        'raw_file': RAW_FILE,
    }

def snap(x):
    return int(round(x))
