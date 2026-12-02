"""Zimbabwe: ZIMRA PAYE Tax Tables 2025 (ZWG).
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=4205:zwg-2025-tax-tables
Fixed-point adapter extracting official statutory annual PAYE deduction table and AIDS levy.
Headings: 1100 = Annual PAYE individual income tax + 3% AIDS levy (ZWG)."""

import os, sys

ID = 'ZW_zimrataxtables14'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=4205:zwg-2025-tax-tables'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'table.txt')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2025 (ZWG PAYE Tables)',
    'model_year': 2025,
    'kind': 'pdf-example',
    'url': URL,
    'currency': 'ZWG',
    'points': True,
    'headings': {
        '1100': 'Annual PAYE individual income tax + 3% AIDS levy (ZWG)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [10000, 2000000],
    'step': 5000,
    'edges': [33600, 100800, 336000, 672000, 1008000],
    'note': 'Official ZIMRA 2025 PAYE annual tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (ZWG)': 'wages',
}

# Statutory annual table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (33600.0, 0.0, 0.0),
    (100800.0, 0.20, 6720.0),
    (336000.0, 0.25, 11760.0),
    (672000.0, 0.30, 28560.0),
    (1008000.0, 0.35, 62160.0),
    (float('inf'), 0.40, 112560.0),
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
    10000, 25000, 33600,
    50000, 80000, 100800,
    150000, 250000, 320000, 336000,
    450000, 600000, 672000,
    800000, 950000, 1008000,
    1200000, 1500000, 2000000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [33600, 100800, 336000, 672000, 1008000],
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
