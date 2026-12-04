"""United States (Kentucky): 2026 Kentucky Employer Withholding Calculator.
URL: https://revenue.ky.gov/Business/Documents/2026%20Withholding%20Tax%20Calculator.xlsx
Official Excel workbook formula (annual frequency=1):
  tax = max(0, round((gross_wages - 3360) * 0.035, 2))
  (2026 KY flat rate 3.5%, 2026 standard deduction $3,360).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fsrevenuekyg0_2026'
URL = 'https://revenue.ky.gov/Business/Documents/2026%20Withholding%20Tax%20Calculator.xlsx'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Kentucky Individual Income Tax Withholding (2026 Calculator)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'spreadsheet',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Kentucky personal income tax withholding [1100]',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'KY'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'KY'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'KY'}}},
    ],
    'range': [0, 300000],
    'step': 1000,
    'edges': [3360],
    'note': 'KY DOR 2026 Withholding Tax Calculator.xlsx (annual): max(0, round((wages - 3360) * 0.035, 2)).',
}

INPUTS = {
    'wages': 'annual gross wages (USD)',
}

STD_DED = 3360.0
RATE = 0.035

INCOMES = [
    2000, 3360, 5000, 10000, 15000, 20000, 25000, 30000, 40000, 50000,
    60000, 75000, 100000, 125000, 150000, 200000, 250000, 300000,
]


def calc_ky_withholding(gross):
    taxable = max(0.0, float(gross) - STD_DED)
    return round(taxable * RATE, 2)


def points():
    pts = []
    for fam in META['families']:
        for inc in INCOMES:
            case = dict(fam['case'])
            case['wages'] = inc
            pts.append({'family': fam['name'], 'case': case, 'amount': inc, 'edges': [3360]})
    return pts


def snap(x):
    return int(round(max(0.0, min(300000.0, float(x)))))


def run(case):
    gross = float(case.get('wages', 0))
    tax = calc_ky_withholding(gross)
    return {'outputs': {'1100:@state': tax}, 'raw_file': '2026_Withholding_Tax_Calculator.xlsx'}
