"""Zimbabwe: ZIMRA PAYE Tax Tables January to July 2023 (ZWL).
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=3431:jan-july-2023-zwl-tax-tables
Fixed-point adapter extracting official statutory annual PAYE deduction table and AIDS levy in ZWL.
Headings: 1100 = Annual PAYE individual income tax + 3% AIDS levy (ZWL)."""

import os, sys

ID = 'ZW_zimrataxtables9'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=3431:jan-july-2023-zwl-tax-tables'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'tables.pdf')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2023 (January to July 2023 ZWL PAYE Tables)',
    'model_year': 2023,
    'kind': 'pdf-example',
    'url': URL,
    'currency': 'ZWL',
    'points': True,
    'headings': {
        '1100': 'Annual PAYE individual income tax + 3% AIDS levy (ZWL)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [100000, 15000000],
    'step': 100000,
    'edges': [641666.69, 2240000.0, 3836000.0, 5432000.0, 7000000.0],
    'note': 'Official ZIMRA January to July 2023 PAYE ZWL annual tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (ZWL)': 'wages',
}

# Statutory annual table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (641666.69, 0.0, 0.0),
    (2240000.0, 0.20, 128333.33),
    (3836000.0, 0.25, 240333.33),
    (5432000.0, 0.30, 432133.34),
    (7000000.0, 0.35, 703733.33),
    (float('inf'), 0.40, 1053733.33),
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
    300000, 641666.69, 1000000, 1500000, 2240000,
    3000000, 3836000, 4500000, 5000000, 5432000,
    6000000, 7000000, 8500000, 12000000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [641666.69, 2240000.0, 3836000.0, 5432000.0, 7000000.0],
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
