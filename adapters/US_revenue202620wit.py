"""United States (Kentucky): Department of Revenue 2026 Withholding Tax Calculator Workbook.
URL: https://revenue.ky.gov/Business/Documents/2026%20Withholding%20Tax%20Calculator.xlsx
Fixed-point adapter. Source saved in raw/US_revenue202620wit/source.xlsx.

Exact workbook formula (sheets 'Hidden Table'!H7 and 'Calculation of Withholding'!D7):
  Annualized wage = gross_pay * pay_periods
  Standard deduction (2026) = $3,360
  Flat tax rate (2026) = 3.5% (0.035)
  Per-period withholding = MAX(0, ((gross_pay * N - 3360) * 0.035) / N)
  For annual period (N = 1): MAX(0, (wages - 3360) * 0.035), rounded to cents.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_revenue202620wit'
URL = 'https://revenue.ky.gov/Business/Documents/2026%20Withholding%20Tax%20Calculator.xlsx'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.xlsx')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Kentucky individual income tax withholding calculator (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'xlsx',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Kentucky state income tax withholding (annualized, 2026)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'KY'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'KY'}}},
    ],
    'range': [0, 300000],
    'step': 1000,
    'edges': [3360],
    'note': 'KY DOR 2026 Withholding Tax Calculator (.xlsx): flat 3.5% rate above $3,360 annual standard deduction regardless of filing status.',
}

INPUTS = {
    'wages': 'annual gross wages (N = 1)',
}

EDGES = [3360]

INCOMES = [
    0, 2000, 3360, 5000, 10000, 20000, 35000, 50000, 75000,
    100000, 150000, 200000, 300000,
]


def calc_ky_withholding(wages):
    return round(max(0.0, (float(wages) - 3360.0) * 0.035), 2)


def points():
    pts = []
    for inc in INCOMES:
        t = calc_ky_withholding(inc)
        pts.append(F.pt(
            'single',
            {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'KY'}},
            inc,
            {'1100:@state': float(t)},
            EDGES,
        ))
    for inc in INCOMES:
        t = calc_ky_withholding(inc)
        pts.append(F.pt(
            'married_no_earner_2c',
            {'wages': inc, 'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'KY'}},
            inc,
            {'1100:@state': float(t)},
            EDGES,
        ))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.xlsx')


def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    t = calc_ky_withholding(float(case.get('wages', 0)))
    return {'outputs': {'1100:@state': float(t)}, 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
