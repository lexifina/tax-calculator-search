"""Zimbabwe: ZIMRA PAYE ZWL Tax Tables August to December 2023.
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=3304:2023-august-december-zwl-tax-tables
Fixed-point adapter extracting official statutory annual PAYE deduction table and AIDS levy in ZWL.
Headings: 1100 = Annual PAYE individual income tax + 3% AIDS levy (ZWL)."""

import os, sys

ID = 'ZW_zimrataxtables8'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=3304:2023-august-december-zwl-tax-tables'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'tables.pdf')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2023 (ZWL PAYE Tables Aug-Dec)',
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
    'range': [1000000, 150000000],
    'step': 500000,
    'edges': [2500000, 7500000, 25000000, 50000000, 75000000],
    'note': 'Official ZIMRA August to December 2023 PAYE ZWL annual tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (ZWL)': 'wages',
}

# Statutory annual table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (2500000.0, 0.0, 0.0),
    (7500000.0, 0.20, 500000.0),
    (25000000.0, 0.25, 875000.0),
    (50000000.0, 0.30, 2125000.0),
    (75000000.0, 0.35, 4625000.0),
    (float('inf'), 0.40, 8375000.0),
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
    1000000, 2000000, 2500000,
    4000000, 6000000, 7500000,
    10000000, 15000000, 20000000, 25000000,
    30000000, 40000000, 50000000,
    60000000, 65000000, 75000000,
    90000000, 120000000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [2500000, 7500000, 25000000, 50000000, 75000000],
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
