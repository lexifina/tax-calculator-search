"""Zimbabwe: ZIMRA PAYE Tax Tables 2020 (RTGS).
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=537:tax-tables-rtgs-2020
Fixed-point adapter extracting official statutory annual PAYE deduction table and AIDS levy in RTGS.
Headings: 1100 = Annual PAYE individual income tax + 3% AIDS levy (RTGS)."""

import os, sys

ID = 'ZW_zimrataxtables16'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=537:tax-tables-rtgs-2020'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'table.txt')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2020 (RTGS PAYE Tables)',
    'model_year': 2020,
    'kind': 'pdf-example',
    'url': URL,
    'currency': 'ZWL',
    'points': True,
    'headings': {
        '1100': 'Annual PAYE individual income tax + 3% AIDS levy (RTGS)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [5000, 1000000],
    'step': 5000,
    'edges': [14000, 52500, 105000, 210000, 350000],
    'note': 'Official ZIMRA 2020 PAYE RTGS annual tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (RTGS)': 'wages',
}

# Statutory annual table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (14000.0, 0.0, 0.0),
    (52500.0, 0.20, 2800.0),
    (105000.0, 0.25, 5425.0),
    (210000.0, 0.30, 10675.0),
    (350000.0, 0.35, 21175.0),
    (float('inf'), 0.40, 38675.0),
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
    7000, 14000, 30000, 52500,
    75000, 105000, 150000, 210000,
    280000, 350000, 450000, 500000,
    600000, 800000, 1000000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [14000, 52500, 105000, 210000, 350000],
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
