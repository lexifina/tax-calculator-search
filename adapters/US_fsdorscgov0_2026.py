"""United States (South Carolina): WH-1603F (Rev. 11/4/25) Formula for Computing 2026 Withholding Tax.
URL: https://dor.sc.gov/sites/dor/files/forms/WH1603F_2026.pdf
Annualized exact formula (verified against WH-1603F 2026 example: $20,100 -> $549.90):
  - Personal Allowance: $5,000 * allowances (if allowances >= 1, else $0)
  - Standard Deduction: min(10% * gross, $7,500) if allowances >= 1, else $0
  - Taxable income = max(0, gross - personal_allowance - std_ded)
  - Tax brackets: 0% up to $3,640; 3% on ($3,640..$18,230] (max $437.70); 6% over $18,230.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fsdorscgov0_2026'
URL = 'https://dor.sc.gov/sites/dor/files/forms/WH1603F_2026.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'South Carolina Individual Income Tax Withholding (2026 WH-1603F)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'South Carolina personal income tax withholding [1100]',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'SC'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'SC'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'SC'}}},
    ],
    'range': [0, 300000],
    'step': 1000,
    'edges': [3640, 18230, 75000],
    'note': 'SC DOR WH-1603F (Rev. 11/4/25) 2026 Withholding Tax Formula (allowance $5,000, std ded 10% max $7,500, brackets $3,640/$18,230 at 0%/3%/6%).',
}

INPUTS = {
    'wages': 'annual gross wages (USD)',
    'married': 'married status (adds 1 spouse allowance on SC W-4)',
    'children': 'dependent allowances (1 per child on SC W-4)',
}

ALLOWANCE_AMT = 5000.0
STD_DED_RATE = 0.10
STD_DED_MAX = 7500.0
B1 = 3640.0
B2 = 18230.0
BASE_B2 = 437.70  # 0.03 * (18230 - 3640)

INCOMES = [
    5000, 10000, 15000, 20100, 25000, 30000, 40000, 50000, 60000,
    75000, 90000, 100000, 125000, 150000, 200000, 250000, 300000,
]


def calc_sc_withholding(gross, married=False, n_children=0):
    allowances = (2 if married else 1) + int(n_children)
    if allowances > 0:
        pers_ex = ALLOWANCE_AMT * allowances
        std_ded = min(gross * STD_DED_RATE, STD_DED_MAX)
    else:
        pers_ex = 0.0
        std_ded = 0.0
    ti = max(0.0, float(gross) - pers_ex - std_ded)
    if ti <= B1:
        tax = 0.0
    elif ti <= B2:
        tax = (ti - B1) * 0.03
    else:
        tax = BASE_B2 + (ti - B2) * 0.06
    return round(tax, 2)


def points():
    pts = []
    for fam in META['families']:
        for inc in INCOMES:
            case = dict(fam['case'])
            case['wages'] = inc
            pts.append({'family': fam['name'], 'case': case, 'amount': inc, 'edges': [3640, 18230, 75000]})
    return pts


def snap(x):
    return int(round(max(0.0, min(300000.0, float(x)))))


def run(case):
    gross = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    n_children = len(case.get('children', []) or [])
    tax = calc_sc_withholding(gross, married=married, n_children=n_children)
    return {'outputs': {'1100:@state': tax}, 'raw_file': 'WH1603F_2026.pdf'}
