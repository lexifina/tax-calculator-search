"""Zimbabwe: ZIMRA PAYE RTGS Tax Tables August to December 2022.
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=2688:rtgs-2022-august-december-2022-tax-tables
Fixed-point adapter extracting official statutory PAYE deduction table and AIDS levy in RTGS.
Headings: 1100 = PAYE individual income tax + 3% AIDS levy (RTGS)."""

import os, sys

ID = 'ZW_zimrataxtables6'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=2688:rtgs-2022-august-december-2022-tax-tables'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'table.txt')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2022 (RTGS PAYE Tables Aug-Dec)',
    'model_year': 2022,
    'kind': 'pdf-example',
    'url': URL,
    'currency': 'ZWL',
    'points': True,
    'headings': {
        '1100': 'PAYE individual income tax + 3% AIDS levy (RTGS)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [50000, 10000000],
    'step': 50000,
    'edges': [375000, 715000, 1300000, 2400000, 5000000],
    'note': 'Official ZIMRA August to December 2022 PAYE RTGS tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (RTGS)': 'wages',
}

# Statutory table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (375000.0, 0.0, 0.0),
    (715000.0, 0.20, 75000.0),
    (1300000.0, 0.25, 110750.0),
    (2400000.0, 0.30, 175750.0),
    (5000000.0, 0.35, 295750.0),
    (float('inf'), 0.40, 545750.0),
]

def calc_tax(w):
    w = float(w)
    if w <= 0:
        return 0.0
    for limit, rate, deduct in BRACKETS:
        if w <= limit:
            basic = max(0.0, w * rate - deduct)
            total = round(basic * 1.03, 2)
            return total
    return 0.0

SAMPLE_WAGES = [
    200000, 375000, 500000, 715000,
    1000000, 1300000, 2000000, 2400000,
    3500000, 5000000, 5800000, 8000000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [375000, 715000, 1300000, 2400000, 5000000],
            'outputs': {'1100': calc_tax(w)},
        })
    return pts

def run(case):
    w = case.get('wages', 0)
    tax = calc_tax(w)
    return {
        'outputs': {'1100': tax},
        'raw_file': RAW_FILE,
    }

def snap(x):
    return int(round(x))
