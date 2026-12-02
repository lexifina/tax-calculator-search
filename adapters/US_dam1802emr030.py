"""Louisiana state income tax withholding tables and formulas.
Promulgated by Louisiana Department of Revenue in LAC 61:I.1501 (LR 44, effective February 16, 2018).
Official source: https://dam.ldr.la.gov/lawspolicies/1802EMR030.pdf (held locally at raw/US_dam1802emr030/page.html).
"""
import os
import sys

ID = 'US_dam1802emr030'
URL = 'https://dam.ldr.la.gov/lawspolicies/1802EMR030.pdf'
RAW_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'raw', ID, 'page.html',
)

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Louisiana state income tax withholding tables and formula (LAC 61:I.1501, LR 44)',
    'tax_year': '2018',
    'model_year': 2018,
    'kind': 'pdf-example',
    'url': URL,
    'currency': 'USD',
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
    'points': True,
    'edges': [12500, 25000, 50000, 100000],
    'note': 'Official Louisiana Department of Revenue Income Tax Withholding Tables and Formulas (LR 44, LAC 61:I.1501, effective February 16, 2018).',
}

INPUTS = {
    'wages': 'annual wages / salary (S)',
    'married': 'filing status (single=1 exemption, married=2 exemptions)',
    'children': 'dependency credits (Y)',
}

# Representative wage points matching midpoints of table brackets
_WAGES = [
    5100, 7500, 10300, 12700, 15100, 17900, 22700, 29900, 45100, 60300, 80300, 99500,
]

def points():
    pts = []
    # 1. Single (1 personal exemption, 0 dependents)
    for w in _WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'LA'}},
            'amount': w,
            'edges': [12500, 50000],
        })
    # 2. Married (2 personal exemptions, 0 dependents)
    for w in _WAGES:
        pts.append({
            'family': 'married',
            'case': {'wages': w, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'LA'}},
            'amount': w,
            'edges': [25000, 100000],
        })
    # 3. Married with 2 dependents (2 personal exemptions, 2 dependents)
    for w in _WAGES:
        pts.append({
            'family': 'married_2c',
            'case': {'wages': w, 'age': 40, 'married': True, 'children': [7, 10], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'LA'}},
            'amount': w,
            'edges': [25000, 100000],
        })
    return pts

def snap(x):
    return int(round(x))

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

def run(case):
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
